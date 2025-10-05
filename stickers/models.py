from django.db import models

class Vehicle(models.Model):
    owner_name = models.CharField(max_length=100, blank=True, null=True)
    sticker_code = models.CharField(max_length=50, unique=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.sticker_code} ({self.owner_name})"


class DetectionLog(models.Model):
    vehicle = models.ForeignKey(Vehicle, on_delete=models.SET_NULL, null=True, blank=True)
    detected_code = models.CharField(max_length=50)
    matched = models.BooleanField(default=False)
    timestamp = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.detected_code} - {'Matched' if self.matched else 'Not matched'}"
