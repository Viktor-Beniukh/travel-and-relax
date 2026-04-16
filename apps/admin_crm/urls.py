from django.urls import path

from apps.admin_crm import views

app_name = "admin_crm"

urlpatterns = [
    path("dashboard/", views.admin_dashboard_view, name="dashboard"),
]
