from django.shortcuts import render, redirect
from django.http import JsonResponse
from .models import Vehicle, DetectionLog
import cv2, numpy as np, pytesseract
import base64
from django.views.decorators.csrf import csrf_exempt
from PIL import Image
from io import BytesIO
pytesseract.pytesseract.tesseract_cmd = "/opt/homebrew/bin/tesseract"


def upload_sticker(request):
    detected_text = None
    matched = False

    if request.method == "POST" and request.FILES.get("image"):
        file = request.FILES["image"].read()
        nparr = np.frombuffer(file, np.uint8)
        img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)

        # OCR
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        detected_text = pytesseract.image_to_string(gray, lang="eng").strip()

        # ตรวจสอบว่ามีในฐานข้อมูลหรือไม่
        try:
            vehicle = Vehicle.objects.get(sticker_code=detected_text)
            matched = True
        except Vehicle.DoesNotExist:
            vehicle = None

        # บันทึก log
        DetectionLog.objects.create(
            vehicle=vehicle, detected_code=detected_text, matched=matched
        )

    return render(
        request,
        "stickers/upload.html",
        {"detected_text": detected_text, "matched": matched},
    )


def report_view(request):
    logs = DetectionLog.objects.order_by("-timestamp")
    return render(request, "stickers/report.html", {"logs": logs})

@csrf_exempt  # ช่วงทดสอบ
def camera_capture(request):
    if request.method == "POST":
        try:
            image_data = request.POST.get("image").split(",")[1]
            img_bytes = base64.b64decode(image_data)
            nparr = np.frombuffer(img_bytes, np.uint8)
            img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)

            gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
            detected_text = pytesseract.image_to_string(gray, lang="eng").strip()

            matched = False
            vehicle = None
            if detected_text:
                try:
                    vehicle = Vehicle.objects.get(sticker_code=detected_text)
                    matched = True
                except Vehicle.DoesNotExist:
                    matched = False

                DetectionLog.objects.create(
                    vehicle=vehicle,
                    detected_code=detected_text,
                    matched=matched
                )

            return JsonResponse({'detected_text': detected_text, 'matched': matched})
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=500)

    # ถ้า GET → render หน้า camera
    return render(request, "stickers/camera.html")

@csrf_exempt
def camera_capture_api(request):
    if request.method == 'POST':
        data_url = request.POST.get('image')
        if not data_url:
            return JsonResponse({'error': 'No image received'})

        # แปลง base64 เป็น image
        header, encoded = data_url.split(',', 1)
        img_data = base64.b64decode(encoded)
        img = Image.open(BytesIO(img_data))

        # OCR
        detected_text = pytesseract.image_to_string(img).strip()

        # ตรวจสอบว่าอยู่ในฐานข้อมูลหรือไม่
        try:
            vehicle = Vehicle.objects.get(sticker_code=detected_text)
            matched = True
        except Vehicle.DoesNotExist:
            vehicle = None
            matched = False

        # บันทึก log
        DetectionLog.objects.create(
            vehicle=vehicle,
            detected_code=detected_text,
            matched=matched
        )

        return JsonResponse({'detected_text': detected_text, 'matched': matched})
    return JsonResponse({'error': 'Invalid request'})

def add_vehicle(request):
    if request.method == "POST":
        sticker_code = request.POST.get("sticker_code").strip()
        owner_name = request.POST.get("owner_name").strip()
        if sticker_code:
            Vehicle.objects.create(sticker_code=sticker_code, owner_name=owner_name)
            return redirect("add_vehicle")  # กลับหน้าบันทึก
    return render(request, "stickers/add_vehicle.html")

def dashboard_view(request):
    return render(request, "stickers/dashboard.html")
