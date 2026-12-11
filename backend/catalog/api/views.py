"""
LAYER 2 — REST API of the configuration module (WBS 5.2).

Read endpoints for every logged-in user (FR-05, FR-06):
  GET /api/catalog/categories/                         active categories + subcategories
  GET /api/catalog/service-areas/                      active service areas
  GET /api/catalog/categories/<id>/departments/?area=  responsible departments (FR-06)
  GET /api/catalog/departments/                        active departments (used by forms)

Administration endpoints, System Administrator only (FR-29, FR-31, FR-32, FR-33):
  /api/admin/departments/      list, create, edit (deactivate with is_active=false)
  /api/admin/categories/       list, create, edit
  /api/admin/subcategories/    list, create, edit
  /api/admin/service-areas/    list, create, edit
  /api/admin/rules/            list, create, edit, delete
"""
from rest_framework import status, viewsets
from rest_framework.response import Response
from rest_framework.views import APIView

from accounts.api.permissions import IsAnyRole, IsSystemAdmin
from catalog.api import serializers as s
from catalog.services import citizen_info, configuration, departments


# ---- read endpoints ------------------------------------------------------------
class CategoryListView(APIView):
    permission_classes = [IsAnyRole]

    def get(self, request):
        return Response(s.CategoryWithSubsOut(citizen_info.categories(), many=True).data)


class ServiceAreaListView(APIView):
    permission_classes = [IsAnyRole]

    def get(self, request):
        return Response(s.ServiceAreaOut(citizen_info.service_areas(), many=True).data)


class ActiveDepartmentListView(APIView):
    permission_classes = [IsAnyRole]

    def get(self, request):
        return Response(s.DepartmentOut(departments.list_active(), many=True).data)


class ResponsibleDepartmentsView(APIView):
    """FR-06."""
    permission_classes = [IsAnyRole]

    def get(self, request, category_id):
        area = request.query_params.get("area")
        info = citizen_info.responsible_departments(category_id, int(area) if area and area.isdigit() else None)
        return Response({
            "category": s.CategoryOut(info["category"]).data,
            "configured": info["configured"],
            "primary": s.ResponsibleDepartmentOut(info["primary"], many=True).data,
            "supporting": s.ResponsibleDepartmentOut(info["supporting"], many=True).data,
        })


# ---- administration endpoints --------------------------------------------------------
class AdminConfigViewSet(viewsets.ViewSet):
    """List / create / edit for one kind of configuration item. Subclasses set the kind and formats."""

    permission_classes = [IsSystemAdmin]
    kind = ""
    input_class = None
    output_class = None

    def _list(self):
        return configuration.list_all(self.kind)

    def _create(self, data, user):
        return configuration.create(self.kind, by=user, **data)

    def _update(self, pk, data, user):
        return configuration.update(self.kind, pk, by=user, **data)

    def _get(self, pk):
        return configuration.get(self.kind, pk)

    def _input(self, request, partial=False):
        serializer = self.input_class(data=request.data, partial=partial)
        serializer.is_valid(raise_exception=True)
        return dict(serializer.validated_data)

    def list(self, request):
        return Response(self.output_class(self._list(), many=True).data)

    def retrieve(self, request, pk=None):
        return Response(self.output_class(self._get(pk)).data)

    def create(self, request):
        obj = self._create(self._input(request), request.user)
        return Response(self.output_class(obj).data, status=status.HTTP_201_CREATED)

    def partial_update(self, request, pk=None):
        return Response(self.output_class(self._update(pk, self._input(request, partial=True), request.user)).data)

    def update(self, request, pk=None):
        return self.partial_update(request, pk)


class AdminDepartmentViewSet(AdminConfigViewSet):
    input_class, output_class = s.DepartmentIn, s.DepartmentOut

    def _list(self):
        return departments.list_all()

    def _get(self, pk):
        return departments.get(pk)

    def _create(self, data, user):
        return departments.create(by=user, **data)

    def _update(self, pk, data, user):
        return departments.update(pk, by=user, **data)


class AdminCategoryViewSet(AdminConfigViewSet):
    kind, input_class, output_class = "category", s.CategoryIn, s.CategoryOut


class AdminSubcategoryViewSet(AdminConfigViewSet):
    kind, input_class, output_class = "subcategory", s.SubcategoryIn, s.SubcategoryOut


class AdminServiceAreaViewSet(AdminConfigViewSet):
    kind, input_class, output_class = "service_area", s.NamedIn, s.ServiceAreaOut


class AdminRuleViewSet(AdminConfigViewSet):
    kind, input_class, output_class = "rule", s.RuleIn, s.RuleOut

    def destroy(self, request, pk=None):
        configuration.delete_rule(pk, by=request.user)
        return Response(status=status.HTTP_204_NO_CONTENT)
