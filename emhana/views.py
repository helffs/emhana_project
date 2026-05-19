import json
from django.shortcuts import render, redirect
from django.contrib.auth import login, logout
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.decorators import login_required
from django.db.models import Count
from django.db.models.functions import TruncDate
from django.utils import timezone
from datetime import timedelta
from .models import Patient, Doctor, Appointment


# 1. Страница авторизации (Вход)
def login_view(request):
    if request.method == 'POST':
        form = AuthenticationForm(data=request.POST)
        if form.is_valid():  # В Django используется is_valid
            user = form.get_user()
            login(request, user)
            return redirect('emhana:dashboard')
    else:
        form = AuthenticationForm()
    return render(request, 'emhana/login.html', {'form': form})


# 2. Выход из системы
def logout_view(request):
    logout(request)
    return redirect('emhana:login')


# 3. Главный Дашборд с аналитикой за 7 дней и Chart.js
@login_required
def dashboard_view(request):
    # Берем дату 7 дней назад
    seven_days_ago = timezone.now().date() - timedelta(days=7)

    # Сбор данных для графика по дням
    daily_appointments = Appointment.objects.filter(date_time__date__gte=seven_days_ago) \
        .annotate(date=TruncDate('date_time')) \
        .values('date') \
        .annotate(count=Count('id')) \
        .order_by('date')

    dates = [obj['date'].strftime('%d.%m.%Y') for obj in daily_appointments]
    counts = [obj['count'] for obj in daily_appointments]

    # Статистика виджетов
    total_patients = Patient.objects.count()
    pending_appointments = Appointment.objects.filter(status='pending').count()

    context = {
        'dates_json': json.dumps(dates),
        'counts_json': json.dumps(counts),
        'total_patients': total_patients,
        'pending_appointments': pending_appointments,
    }

    return render(request, 'dashboard.html', context)


# 4. Список всех приемов с возможностью фильтрации
@login_required
def appointment_list_view(request):
    appointments = Appointment.objects.all().order_by('-date_time')

    # Логика фильтрации
    status_filter = request.GET.get('status')
    doctor_filter = request.GET.get('doctor_id')

    if status_filter:
        appointments = appointments.filter(status=status_filter)
    if doctor_filter:
        appointments = appointments.filter(doctor_id=doctor_filter)

    doctors = Doctor.objects.all()

    context = {
        'appointments': appointments,
        'doctors': doctors,
    }

    return render(request, 'appointment_list.html', context)


# 5. Создание записи (с автоматической регистрацией нового пациента)
@login_required
def appointment_create_view(request):
    if request.method == 'POST':
        iin = request.POST.get('iin')
        full_name = request.POST.get('full_name')
        phone = request.POST.get('phone')
        doctor_id = request.POST.get('doctor_id')
        date_time = request.POST.get('date_time')
        notes = request.POST.get('notes')

        # Регистрируем пациента или находим существующего по ИИН
        patient, created = Patient.objects.get_or_create(
            iin=iin,
            defaults={'full_name': full_name, 'phone': phone}
        )

        # Создаем сам прием
        Appointment.objects.create(
            patient=patient,
            doctor_id=doctor_id,
            date_time=date_time,
            notes=notes
        )

        return redirect('emhana:appointment_list')

    doctors = Doctor.objects.all()
    return render(request, 'appointment_create.html', {'doctors': doctors})