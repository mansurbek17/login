from django.shortcuts import render, redirect, get_object_or_404
from django.http import HttpResponse, JsonResponse
from .models import *
from .forms import *
import qrcode
from io import BytesIO
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib.utils import ImageReader


# Bosh sahifa
def index(request):
    word = request.GET.get('word', '').strip()
    if word:
        car = Car.objects.filter(model__istartswith=word)
    else:
        car = Car.objects.all()
    avtosalon = Avtosalon.objects.all()
    brend = Brend.objects.all()
    cat = Category.objects.all()
    return render(request, 'index.html', {
        "avtosalon": avtosalon,
        "brend": brend,
        "cat": cat,
        "cars": car
    })


# Kategoriya bo‘yicha filtrlash
def category(request, pk):
    cars = Car.objects.filter(category__id=pk)
    cat = Category.objects.all()
    current_cat = get_object_or_404(Category, pk=pk)
    return render(request, 'category.html', {
        "cars": cars,
        "cat": cat,
        "current_cat": current_cat
    })


# Batafsil ko‘rinish
def detail_car(request, pk):
    car = get_object_or_404(Car, pk=pk)
    car_url = request.build_absolute_uri(car.get_absolute_url())
    qr = qrcode.make(car_url)
    buffer = BytesIO()
    qr.save(buffer, format="PNG")
    qr_code_base64 = base64.b64encode(buffer.getvalue()).decode()
    return render(request, 'detail_car.html', {
        "car": car,
        "qr_code": qr_code_base64
    })


# PDF yaratish (A4, rasm va QR kod bilan)
def car_pdf(request, pk):
    car = get_object_or_404(Car, pk=pk)

    # QR kod yaratish (mashinaning URL'iga)
    qr_img = qrcode.make(request.build_absolute_uri(car.get_absolute_url()))
    qr_buffer = BytesIO()
    qr_img.save(qr_buffer, format="PNG")
    qr_buffer.seek(0)

    # PDF tayyorlash
    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="car_{car.pk}.pdf"'

    c = canvas.Canvas(response, pagesize=A4)
    width, height = A4

    # Matnlar
    c.setFont("Helvetica-Bold", 14)
    c.drawString(50, height - 50, f"Brend: {car.brend}")
    c.drawString(50, height - 80, f"Model: {car.model}")
    c.drawString(50, height - 110, f"Price: {car.price}$")
    c.drawString(50, height - 140, f"Color: {car.color}")
    c.drawString(50, height - 170, f"Description: {car.context}")  # <--- tuzatildi

    # Rasm
    if car.image:
        c.drawImage(ImageReader(car.image), 50, height - 400, width=200, height=150)

    # QR kod
    c.drawImage(ImageReader(qr_buffer), width - 200, height - 200, width=150, height=150)

    c.showPage()
    c.save()
    return response


# Mashina qo‘shish
def add_car(request):
    if request.method == 'POST':
        form = CarForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            return redirect('index')
    else:
        form = CarForm()
    return render(request, 'add_car.html', {"form": form})


# Salon bo‘yicha mashinalar
def salon_car(request, brend_pk, salon_pk):
    cars = Car.objects.filter(brend=brend_pk, salon=salon_pk)
    cat = Category.objects.all()
    brend = Brend.objects.all()
    return render(request, 'salon_car.html', {
        "salon_pk": salon_pk,
        "cars": cars,
        "brend": brend,
        "cat": cat
    })
