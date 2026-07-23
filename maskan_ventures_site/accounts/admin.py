from django.contrib import admin
from .models import BuyerProfile, FavoriteFolder, Favorite, SavedSearch, ViewHistory, Appointment, Notification


@admin.register(BuyerProfile)
class BuyerProfileAdmin(admin.ModelAdmin):
    list_display = ("user", "phone", "notify_email")


@admin.register(SavedSearch)
class SavedSearchAdmin(admin.ModelAdmin):
    list_display = ("name", "user", "county", "property_type", "is_active")
    list_filter = ("is_active", "property_type")


@admin.register(Favorite)
class FavoriteAdmin(admin.ModelAdmin):
    list_display = ("user", "property", "folder", "created_at")


@admin.register(FavoriteFolder)
class FavoriteFolderAdmin(admin.ModelAdmin):
    list_display = ("name", "user")


@admin.register(ViewHistory)
class ViewHistoryAdmin(admin.ModelAdmin):
    list_display = ("user", "property", "viewed_at")


@admin.register(Appointment)
class AppointmentAdmin(admin.ModelAdmin):
    list_display = ("user", "property", "appointment_type", "requested_datetime", "status", "agent")
    list_filter = ("status", "appointment_type")


@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = ("user", "notification_type", "message", "is_read", "created_at")
    list_filter = ("notification_type", "is_read")
