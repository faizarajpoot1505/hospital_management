from django.shortcuts import render, redirect, get_object_or_404
from .forms import AppointmentForm
from .models import Appointment, Prescription, Bill
from .forms import PrescriptionForm, BillForm
from django.contrib.auth.decorators import login_required
from django.contrib.auth import get_user_model
User = get_user_model()

# Create your views here.
def book_appointment(request):
    if request.user.role != 'patient':
        return redirect('login')
    
    if request.method == 'POST':
        form = AppointmentForm(request.POST)
        if form.is_valid():
            appointment = form.save(commit=False)
            appointment.patient = request.user  # current logged in user
            appointment.save()
            return redirect('appointment_success')
    else:
        form = AppointmentForm()

    return render(request, 'appointments/book_appointment.html', {'form': form})


def appointment_success(request):
    return render(request, 'appointments/success.html')


@login_required
def doctor_appointments(request):
    appointments = Appointment.objects.filter(doctor=request.user)
    return render(request, 'appointments/doctor_appointments.html', {'appointments': appointments})


@login_required
def add_prescription(request, appointment_id):
    appointment = get_object_or_404(
        Appointment,
        id=appointment_id,
        doctor=request.user
    )

    prescription = getattr(appointment, 'prescription', None)

    if request.method == 'POST':
        form = PrescriptionForm(request.POST, instance=prescription)

        if form.is_valid():
            pres = form.save(commit=False)
            pres.appointment = appointment
            pres.save()

            # ✅ Create bill only if not already created
            if not hasattr(appointment, 'bill'):
                consultation_fee = 500
                medicine_charges = 200
                total_amount = consultation_fee + medicine_charges

                Bill.objects.create(
                    appointment=appointment,
                    patient=appointment.patient,   # ✅ ADD
                    doctor=appointment.doctor,     # ✅ ADD (MAIN FIX)
                    consultation_fee=consultation_fee,
                    medicine_charges=medicine_charges,
                    total_amount=total_amount,
                    description="Consultation + Medicines",
                    status='pending'
                )

            return redirect('doctor_appointments')

    else:
        form = PrescriptionForm(instance=prescription)

    return render(request, 'appointments/add_prescription.html', {
        'form': form,
        'appointment': appointment,
        'prescription': prescription
    })



@login_required
def patient_dashboard(request):
    if request.user.role != 'patient':
        return redirect('login')
    
    appointments = Appointment.objects.filter(patient=request.user)
    bills = Bill.objects.filter(appointment__patient=request.user)

    return render(request, 'appointments/patient_dashboard.html', {'appointments': appointments, 'bills': bills})



def mark_completed(request, appointment_id):
    appointment = get_object_or_404(Appointment, id=appointment_id)

    if request.user != appointment.doctor:
        return redirect('doctor_appointments')
    
    appointment.status = 'completed'
    appointment.save()

    return redirect('doctor_appointments')

def cancel_appointment(request, appointment_id):
    appointment = get_object_or_404(Appointment, id=appointment_id)

    if request.user != appointment.doctor:
        return redirect('doctor_appointments')
    
    appointment.status = 'cancelled'
    appointment.save()

    return redirect('doctor_appointments')



@login_required
def create_bill(request, appointment_id):
    appointment = Appointment.objects.get(id=appointment_id)

    # Sirf doctor hi bana sakta hai
    if request.user != appointment.doctor:
        return redirect('doctor_appointments')

    # Duplicate bill prevent
    if hasattr(appointment, 'bill'):
        return redirect('doctor_appointments')

    if request.method == 'POST':
        form = BillForm(request.POST)
        if form.is_valid():
            bill = form.save(commit=False)
            bill.appointment = appointment
            bill.patient = appointment.patient
            bill.doctor = appointment.doctor

            bill.consultation_fee = 500
            bill.medicine_charges = 200
            bill.total_amount = bill.consultation_fee + bill.medicine_charges

            bill.save()
            return redirect('doctor_appointments')
    else:
        form = BillForm()

    return render(request, 'appointments/create_bill.html', {'form': form})


@login_required
def pay_bill(request, bill_id):
    bill = Bill.objects.get(id=bill_id)

    if request.user != bill.patient:
        return redirect('patient_dashboard')

    bill.status = 'paid'
    bill.save()

    return redirect('patient_dashboard')


@login_required
def medical_history(request):
    if request.user.role != 'patient':
        return redirect('login')

    appointments = Appointment.objects.filter(
        patient=request.user
    ).order_by('-date')

    return render(request, 'appointments/medical_history.html', {
        'appointments': appointments
    })


@login_required
def reports(request):
    if request.user.role != 'doctor':
        return redirect('login')

    total_patients = User.objects.filter(role='patient').count()
    total_doctors = User.objects.filter(role='doctor').count()
    total_appointments = Appointment.objects.count()

    total_revenue = 0
    from .models import Bill
    bills = Bill.objects.all()
    for bill in bills:
        total_revenue += bill.total_amount

    return render(request, 'appointments/reports.html', {
        'total_patients': total_patients,
        'total_doctors': total_doctors,
        'total_appointments': total_appointments,
        'total_revenue': total_revenue
    })


