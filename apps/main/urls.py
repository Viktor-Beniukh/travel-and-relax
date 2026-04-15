from django.urls import path

from apps.main import views

app_name = "main"

urlpatterns = [
    path("", views.home_page_view, name="home"),
    path("about/", views.about_view, name="about"),
    path("contact/", views.contact_view, name="contact"),
    path("reviews/", views.reviews_view, name="reviews"),
    path("reviews/create/", views.create_review_view, name="create_review"),
    path("reviews/partial/", views.reviews_partial_view, name="reviews_partial"),
    path("blog/", views.blog_view, name="blog"),
    path("navbar-partial/", views.navbar_partial_view, name="navbar_partial"),
    path("message-partial/", views.message_partial_view, name="message_partial"),
]
