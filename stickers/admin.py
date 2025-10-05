from django.contrib import admin
from .models import Vehicle, DetectionLog

@admin.register(Vehicle)
class VehicleAdmin(admin.ModelAdmin):
    list_display = ("sticker_code", "owner_name", "created_at")
    search_fields = ("sticker_code", "owner_name")

@admin.register(DetectionLog)
class DetectionLogAdmin(admin.ModelAdmin):
    list_display = ("detected_code", "vehicle", "matched", "timestamp")
    list_filter = ("matched", "timestamp")
    search_fields = ("detected_code", "vehicle__sticker_code", "vehicle__owner_name")
