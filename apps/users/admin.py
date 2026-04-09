from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from apps.users.models import User


@admin.register(User)
class UserAdmin(UserAdmin):
    list_display = UserAdmin.list_display + ("phone_number", "id")
    search_fields = ("email", "username", "first_name", "last_name")

    fieldsets = UserAdmin.fieldsets + (
        (("Additional info", {"fields": ("phone_number", )}),)
    )
    add_fieldsets = UserAdmin.add_fieldsets + (
        (
            (
                "Additional info",
                {
                    "fields": (
                        "first_name",
                        "last_name",
                        "email",
                        "phone_number",
                    )
                },
            ),
        )
    )
