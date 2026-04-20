from django.urls import path

from apps.admin_crm import views

app_name = "admin_crm"

urlpatterns = [
    path("dashboard/", views.admin_dashboard_view, name="dashboard"),
    path("users/", views.all_users_view, name="user_list"),
    path("users/<int:person_id>/edit-role/", views.edit_user_role_view, name="edit_role"),
]
