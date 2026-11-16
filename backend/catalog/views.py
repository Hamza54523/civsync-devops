"""
Catalog API. For now only a read-only department list, used by the
administrator's officer form. Full department management comes in WBS 5.2.
"""
from rest_framework import generics

from accounts.permissions import IsSystemAdmin

from .models import Department
from .serializers import DepartmentSerializer


class DepartmentListView(generics.ListAPIView):
    serializer_class = DepartmentSerializer
    permission_classes = [IsSystemAdmin]
    queryset = Department.objects.filter(is_active=True)
