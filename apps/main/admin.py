from django.contrib import admin

from apps.main.models import Review


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ("user", "created_at", "is_checked", "id")
    list_filter = ("created_at", "is_checked",)
    search_fields = ("user",)
