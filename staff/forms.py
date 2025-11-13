from django import forms
from .models import Expense, Staff, Attendance, WorkEntry, WorkSession

# ---------------------
# Staff Form
# ---------------------
class StaffForm(forms.ModelForm):
    class Meta:
        model = Staff
        fields = ['name', 'email', 'phone', 'shift_start', 'shift_end']
        widgets = {
            'shift_start': forms.TimeInput(format='%H:%M', attrs={'type': 'time'}),
            'shift_end': forms.TimeInput(format='%H:%M', attrs={'type': 'time'}),
        }

# ---------------------
# Attendance Form
# Only staff + status (no in/out or breaks in model)
# ---------------------
class AttendanceForm(forms.ModelForm):
    class Meta:
        model = Attendance
        fields = ['staff', 'status']

# ---------------------
# WorkSession Form (for multiple in/out)
# ---------------------
class WorkSessionForm(forms.ModelForm):
    class Meta:
        model = WorkSession
        fields = ['in_time', 'out_time']
        widgets = {
            'in_time': forms.TimeInput(format='%H:%M', attrs={'type': 'time'}),
            'out_time': forms.TimeInput(format='%H:%M', attrs={'type': 'time'}),
        }

# ---------------------
# WorkEntry Form
# ---------------------
class WorkEntryForm(forms.ModelForm):
    class Meta:
        model = WorkEntry   
        fields = '__all__'

from django import forms
from django.contrib.auth.forms import PasswordResetForm
from django.contrib.auth.models import User

class CustomPasswordResetForm(PasswordResetForm):
    def clean_email(self):
        email = self.cleaned_data.get("email")
        if not User.objects.filter(email=email).exists():
            raise forms.ValidationError("This email is not registered. Please sign up first.")
        return email
from django import forms
from django.contrib.auth.forms import SetPasswordForm
import re

def validate_password(password):
    if len(password) < 8:
        return "Password must be at least 8 characters."
    if not re.search(r'[A-Za-z]', password):
        return "Password must contain at least one letter."
    if not re.search(r'\d', password):
        return "Password must contain at least one number."
    if not re.search(r'[@$%^&*()_+!]', password):
        return "Password must contain at least one special character."
    return None

class CustomSetPasswordForm(SetPasswordForm):
    def clean_new_password1(self):
        password = self.cleaned_data.get('new_password1')
        error = validate_password(password)
        if error:
            raise forms.ValidationError(error)
        return password

from django import forms
from .models import CleaningEntry

class CleaningEntryForm(forms.ModelForm):
    class Meta:
        model = CleaningEntry
        fields = ['activity_type']
        widgets = {
            'activity_type': forms.Select(attrs={'class': 'form-control'})
        }   




class ExpenseForm(forms.ModelForm):
    class Meta:
        model = Expense
        fields = ['type', 'amount', 'date', 'description']
