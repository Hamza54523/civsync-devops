"""
LAYER 2 — REST API of the citizen reporting module (WBS 5.3).

POST /api/reports/                          submit a report with up to 3 photos (Citizen)   FR-07, FR-08, FR-09
GET  /api/reports/mine/                     the citizen's own reports, newest first           FR-11
GET  /api/reports/<id>/                     one report with status history (owner or admin)   FR-10
GET  /api/reports/<id>/photos/<photo_id>/   an evidence photo (owner or admin)
"""
from django.http import FileResponse
from rest_framework import status
from rest_framework.parsers import FormParser, MultiPartParser
from rest_framework.response import Response
from rest_framework.throttling import ScopedRateThrottle
from rest_framework.views import APIView

from accounts.api.permissions import IsAnyRole, IsCitizen
from reports.api import serializers as s
from reports.services import submission


class ReportSubmitView(APIView):
    permission_classes = [IsCitizen]
    parser_classes = [MultiPartParser, FormParser]
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "report_submit"

    def post(self, request):
        data = s.ReportIn(data=request.data)
        data.is_valid(raise_exception=True)
        report = submission.submit_report(request.user, photos=request.FILES.getlist("photos"),
                                          **data.validated_data)
        return Response({"detail": f"Your report has been received. Your reference is {report.reference}.",
                         "report": s.ReportDetailOut(report).data}, status=status.HTTP_201_CREATED)


class MyReportsView(APIView):
    permission_classes = [IsCitizen]

    def get(self, request):
        return Response(s.ReportListOut(submission.my_reports(request.user), many=True).data)


class ReportDetailView(APIView):
    permission_classes = [IsAnyRole]

    def get(self, request, report_id):
        return Response(s.ReportDetailOut(submission.get_report_for(request.user, report_id)).data)


class ReportPhotoView(APIView):
    permission_classes = [IsAnyRole]

    def get(self, request, report_id, photo_id):
        photo = submission.get_photo_for(request.user, report_id, photo_id)
        response = FileResponse(photo.image.open("rb"), content_type=photo.content_type)
        response["Cache-Control"] = "private, max-age=300"
        response["X-Content-Type-Options"] = "nosniff"
        return response
