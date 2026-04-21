from django.urls import path

from apps.admin_crm import views

app_name = "admin_crm"

urlpatterns = [
    path(
        "dashboard/",
        views.admin_dashboard_view,
        name="dashboard"
    ),
    path(
        "users/",
        views.all_users_view,
        name="user_list"
    ),
    path(
        "subscribers/",
        views.all_subscribers_view,
        name="subscriber_list"
    ),
    path(
        "subscribers/partial/",
        views.all_subscribers_view_partial,
        name="subscriber_list_partial"
    ),
    path(
        "users/<int:person_id>/edit-role/",
        views.edit_user_role_view,
        name="edit_role"
    ),
]
