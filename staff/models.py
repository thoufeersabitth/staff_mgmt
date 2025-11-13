from datetime import timedelta, datetime
from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone

# ---------------------------
# Staff model with Role
# ---------------------------
class Staff(models.Model):
    ROLE_CHOICES = [
        ('staff', 'Staff'),
        ('manager', 'Manager'),
    ]

    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name="staff_profile",
        null=True,
        blank=True
    )
    name = models.CharField(max_length=100)
    email = models.EmailField(max_length=254, null=True, blank=True)
    phone = models.CharField(max_length=15, null=True, blank=True)
    shift_start = models.TimeField(null=True, blank=True)
    shift_end = models.TimeField(null=True, blank=True)
    role = models.CharField(max_length=10, choices=ROLE_CHOICES, default='staff')
    is_approved = models.BooleanField(default=False)
    date_joined = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return f"{self.name} ({self.get_role_display()})"

# ---------------------------
# Service model
# ---------------------------
class Service(models.Model):
    name = models.CharField(max_length=100)

    def __str__(self):
        return self.name

# ---------------------------
# Attendance model
# ---------------------------
class Attendance(models.Model):
    staff = models.ForeignKey(Staff, on_delete=models.CASCADE)
    date = models.DateField()
    status = models.CharField(
        max_length=10,
        choices=[('Present', 'Present'), ('Absent', 'Absent')],
        default='Present'
    )
    is_leave = models.BooleanField(default=False)

    class Meta:
        unique_together = ('staff', 'date')

    def __str__(self):
        return f"{self.staff.name} - {self.date} - {self.status}"

# ---------------------------
# WorkSession model
# ---------------------------
class WorkSession(models.Model):
    attendance = models.ForeignKey(Attendance, on_delete=models.CASCADE, related_name='sessions')
    in_time = models.TimeField()
    out_time = models.TimeField(null=True, blank=True)

    def __str__(self):
        return f"{self.attendance.staff.name} - {self.in_time} to {self.out_time}"

    @property
    def worked_time(self):
        if self.out_time:
            dt_in = datetime.combine(self.attendance.date, self.in_time)
            dt_out = datetime.combine(self.attendance.date, self.out_time)
            return dt_out - dt_in
        return timedelta(0)

# ---------------------------
# WorkEntry model
# ---------------------------
# ---------------------------
# models.py
class WorkEntry(models.Model):
    PAYMENT_METHODS = (
        ('cash', 'Cash'),
        ('gpay', 'GPay'),
    )
    staff = models.ForeignKey(Staff, on_delete=models.CASCADE)
    service = models.ForeignKey(Service, on_delete=models.CASCADE)
    date = models.DateField()
    description = models.TextField(null=True, blank=True)
    bank_charge = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    service_charge = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    name = models.CharField(max_length=100, null=True, blank=True)
    phone = models.CharField(max_length=15, null=True, blank=True)
    address = models.TextField(null=True, blank=True)
    daily_entry_number = models.IntegerField(default=0)
    is_done = models.BooleanField(default=False)
    payment_method = models.CharField(
        max_length=10,
        choices=PAYMENT_METHODS,
        default='cash'
    )

ACTIVITY_CHOICES = [
    ('cleaning_desk', 'Desk Cleaning'),
    ('cleaning_washroom', 'Washroom Cleaning'),
    ('cleaning_hall', 'Hall Cleaning'),
    ('cleaning_kitchen', 'Kitchen Cleaning'),
    ('cleaning_window', 'Windows Cleaning'),
    ('cleaning_deep', 'Deep Cleaning'),
]

class CleaningEntry(models.Model):
    staff = models.ForeignKey(Staff, on_delete=models.CASCADE)
    date = models.DateField(auto_now_add=True)
    activity_type = models.CharField(max_length=50, choices=ACTIVITY_CHOICES)
    description = models.TextField(blank=True, null=True)
    points = models.IntegerField(default=0)
    is_completed = models.BooleanField(default=False)
    is_approved = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.staff.name} - {self.activity_type} ({self.date})"

    

class Expense(models.Model):
    type = models.CharField(max_length=100)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    date = models.DateField(default=timezone.now)
    description = models.TextField(blank=True, null=True)

    def __str__(self):
        return f"{self.type} - ₹{self.amount}"
