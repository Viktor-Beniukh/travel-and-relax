from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.utils.safestring import mark_safe

from apps.users.models import User, Profile


@admin.register(User)
class UserAdmin(UserAdmin):
    list_display = UserAdmin.list_display + ("phone_number", "role", "id")
    search_fields = ("email", "username", "first_name", "last_name")
    list_filter = ("role",)

    fieldsets = UserAdmin.fieldsets + (
        (("Additional info", {"fields": ("phone_number", "role", )}),)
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
                        "role",
                    )
                },
            ),
        )
    )


@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ("user", "created_at", "updated_at", "image_show")
    list_filter = ("user", "created_at", "updated_at")
    search_fields = ("user",)

    def image_show(self, obj):
        if obj.image:
            return mark_safe(
                "<img src='{}' width='30' />".format(obj.image.url)
            )
        return "None"

    image_show.short_description = "Avatar"
