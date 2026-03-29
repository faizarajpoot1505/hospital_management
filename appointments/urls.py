from django.urls import path
from . import views

urlpatterns = [
    path('book/', views.book_appointment, name='book_appointment'),
    path('success/', views.appointment_success, name='appointment_success'),
    path('patient/dashboard/', views.patient_dashboard, name='patient_dashboard'),
    path('doctor/', views.doctor_appointments, name='doctor_appointments'),
    path('add-prescription/<int:appointment_id>/', views.add_prescription, name='add_prescription'),
    path('complete/<int:appointment_id>/', views.mark_completed, name='mark_completed'),
    path('cancel/<int:appointment_id>/', views.cancel_appointment, name='cancel_appointment'),
    path('create-bill/<int:appointment_id>/', views.create_bill, name='create_bill'),
    path('pay-bill/<int:bill_id>/', views.pay_bill, name='pay_bill'),
    path('medical-history/', views.medical_history, name='medical_history'),
    path('reports/', views.reports, name='reports'),

]

