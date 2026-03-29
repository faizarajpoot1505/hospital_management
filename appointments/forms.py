from django import forms
from .models import Appointment, Prescription, Bill
from django.contrib.auth import get_user_model
from datetime import date

User = get_user_model()

class AppointmentForm(forms.ModelForm):
    class Meta:
        model = Appointment
        fields = ['doctor', 'date', 'time']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        # sirf doctors show hon
        self.fields['doctor'].queryset = User.objects.filter(role='doctor')
    
    def clean_date(self):
        selected_date = self.cleaned_data['date']
        if selected_date < date.today():
            raise forms.ValidationError("You cannot select a past date")
        return selected_date

    def clean(self):
        cleaned_data = super().clean()
        doctor = cleaned_data.get('doctor')
        date_val = cleaned_data.get('date')
        time = cleaned_data.get('time')

        # Check doctor availability
        if doctor and date_val and time:
            if Appointment.objects.filter(
                doctor=doctor,
                date=date_val,
                time=time
            ).exists():
                raise forms.ValidationError("Doctor already has an appointment at this time")

        return cleaned_data
    


class PrescriptionForm(forms.ModelForm):
    class Meta:
        model = Prescription
        fields = ['medicines', 'notes']
        

class BillForm(forms.ModelForm):
    class Meta:
        model = Bill
        fields = [ 'description']
        

