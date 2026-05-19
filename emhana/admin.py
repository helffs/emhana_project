from django.contrib import admin
from .models import Patient, Doctor, Appointment

# Перерегистрируем, если они уже были частично задеты
admin.site.unregister(Patient) if admin.site.is_registered(Patient) else None
admin.site.unregister(Doctor) if admin.site.is_registered(Doctor) else None
admin.site.unregister(Appointment) if admin.site.is_registered(Appointment) else None

@admin.register(Patient)
class PatientAdmin(admin.ModelAdmin):
    list_display = ('iin', 'full_name', 'phone', 'created_at')
    search_fields = ('iin', 'full_name')

@admin.register(Doctor)
class DoctorAdmin(admin.ModelAdmin):
    list_display = ('user', 'specialty')
    search_fields = ('user__username', 'user__first_name', 'user__last_name', 'specialty')

@admin.register(Appointment)
class AppointmentAdmin(admin.ModelAdmin):
    list_display = ('patient', 'doctor', 'date_time', 'status')
    list_filter = ('status', 'doctor', 'date_time')
    search_fields = ('patient__full_name', 'patient__iin')