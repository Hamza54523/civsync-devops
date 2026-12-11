from django.urls import path

from reports.api import views

urlpatterns = [
    path("reports/", views.ReportSubmitView.as_view(), name="report-submit"),
    path("reports/mine/", views.MyReportsView.as_view(), name="report-mine"),
    path("reports/<int:report_id>/", views.ReportDetailView.as_view(), name="report-detail"),
    path("reports/<int:report_id>/photos/<int:photo_id>/", views.ReportPhotoView.as_view(), name="report-photo"),
]
