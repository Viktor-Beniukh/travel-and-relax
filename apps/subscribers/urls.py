from django.urls import path

from apps.subscribers import views

app_name = "subscribers"


urlpatterns = [
    path("subscribe/", views.subscribe_view, name="subscribe"),
]
