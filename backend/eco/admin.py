from django.contrib import admin

from .models import Activity, Badge, Category, Completion, Profile


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ["name", "slug", "icon", "color", "order"]
    prepopulated_fields = {"slug": ["name"]}


@admin.register(Activity)
class ActivityAdmin(admin.ModelAdmin):
    list_display = ["title", "category", "points", "co2_saved", "difficulty", "is_active"]
    list_filter = ["category", "difficulty", "is_active"]
    search_fields = ["title"]


@admin.register(Badge)
class BadgeAdmin(admin.ModelAdmin):
    list_display = ["name", "rule", "threshold", "category"]


@admin.register(Completion)
class CompletionAdmin(admin.ModelAdmin):
    list_display = ["user", "activity", "points", "created_at"]
    list_filter = ["activity__category"]


@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ["user", "points", "avatar_icon"]
