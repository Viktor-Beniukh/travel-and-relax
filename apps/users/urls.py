from django.urls import path

from apps.users import views

app_name = "users"

urlpatterns = [
    path("register/", views.register_view, name="register"),
    path("login/", views.login_view, name="login"),
    path("logout/", views.logout_view, name="logout"),
    path("account/", views.profile_view, name="profile"),
    path("account/bookings/", views.user_bookings_view, name="user_bookings"),
    path("account/posts/", views.user_posts_view, name="user_posts"),
    path("account/edit-user/", views.edit_user_view, name="edit_user"),
    path("account/edit-profile/", views.edit_profile_view, name="edit_profile"),
    path("<int:pk>/change-password/", views.password_change_view, name="password_change"),
    path("password-success/", views.password_success_view, name="password_success"),
    path(
        "reset_password/", views.password_reset_view, name="reset_password"
    ),
    path(
        "reset_password_sent/",
        views.password_reset_done_view,
        name="password_reset_done"
    ),
    path(
        "reset_password_confirm/<uidb64>/<token>/",
        views.password_reset_confirm_view,
        name="password_reset_confirm"
    ),
    path(
        "reset_password_complete/",
        views.password_reset_complete_view,
        name="password_reset_complete"
    ),
]
