from django.urls import path

from . import views

urlpatterns = [
    path("catalog/departments/", views.DepartmentListView.as_view(), name="department-list"),
]
