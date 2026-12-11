from django.urls import path
from rest_framework.routers import SimpleRouter

from catalog.api import views

router = SimpleRouter()
router.register("admin/departments", views.AdminDepartmentViewSet, basename="admin-department")
router.register("admin/categories", views.AdminCategoryViewSet, basename="admin-category")
router.register("admin/subcategories", views.AdminSubcategoryViewSet, basename="admin-subcategory")
router.register("admin/service-areas", views.AdminServiceAreaViewSet, basename="admin-service-area")
router.register("admin/rules", views.AdminRuleViewSet, basename="admin-rule")

urlpatterns = [
    path("catalog/categories/", views.CategoryListView.as_view(), name="category-list"),
    path("catalog/categories/<int:category_id>/departments/", views.ResponsibleDepartmentsView.as_view(),
         name="category-departments"),
    path("catalog/service-areas/", views.ServiceAreaListView.as_view(), name="service-area-list"),
    path("catalog/departments/", views.ActiveDepartmentListView.as_view(), name="department-list"),
] + router.urls
