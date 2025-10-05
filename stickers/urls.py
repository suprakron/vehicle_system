from django.urls import path
from .views import upload_sticker, report_view,camera_capture,add_vehicle,dashboard_view,camera_capture_api

urlpatterns = [
     path('', dashboard_view, name='dashboard'),
    path('report/', report_view, name='report'),
    path('camera/', camera_capture, name='camera'),
    path('add/', add_vehicle, name='add_vehicle'),
    path('camera/api/', camera_capture_api, name='camera_api'),
]
