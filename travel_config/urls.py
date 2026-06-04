"""
URL configuration for travel_config project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""

from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", include("apps.main.urls", namespace="main")),
    path("users/", include("apps.users.urls", namespace="users")),
    path("subscribers/", include("apps.subscribers.urls", namespace="subscribers")),
    path("admin-crm/", include("apps.admin_crm.urls", namespace="admin_crm")),
    path("destinations/", include("apps.destinations.urls", namespace="destinations")),
    path("bookings/", include("apps.booking.urls", namespace="booking")),
    path("payments/", include("apps.payments.urls", namespace="payments")),
    path("reviews/", include("apps.reviews.urls", namespace="reviews")),
    path("blog/", include("apps.blog.urls", namespace="blog")),
] + static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)

if settings.DEBUG:
    from debug_toolbar.toolbar import debug_toolbar_urls

    urlpatterns += debug_toolbar_urls()
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

handler404 = "travel_config.views.custom_404"
handler500 = "travel_config.views.custom_500"
