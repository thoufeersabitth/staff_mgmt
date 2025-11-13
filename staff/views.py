from calendar import monthrange
from decimal import Decimal
from datetime import datetime, date, time, timedelta, timezone
from django.contrib.auth import views as auth_views
from datetime import datetime, date, timedelta
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.views import View
from .models import ACTIVITY_CHOICES, CleaningEntry, Expense, Staff, Attendance, WorkSession
from django.shortcuts import render, get_object_or_404, redirect
from django.utils.timezone import now
from django.db.models import Sum
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.contrib import messages
from django.utils.dateparse import parse_date
from django.core.mail import send_mail
from django.contrib.auth.tokens import default_token_generator
from django.utils.http import urlsafe_base64_encode
from django.utils.encoding import force_bytes
from django.conf import settings
from django.contrib.auth.views import PasswordResetConfirmView
from django.urls import reverse_lazy
from .models import Staff, Service, WorkEntry, Attendance, WorkSession
from .forms import CleaningEntryForm, CustomSetPasswordForm, CustomSetPasswordForm, ExpenseForm, StaffForm, validate_password, CustomPasswordResetForm
from datetime import datetime, date, timedelta
from django.shortcuts import render, get_object_or_404
from django.contrib.auth.decorators import login_required
from staff.models import Staff, Attendance, WorkSession
from django.views.generic import ListView, CreateView
from django.shortcuts import redirect
from django.contrib.auth.mixins import LoginRequiredMixin
from .models import CleaningEntry, Staff
from .forms import CleaningEntryForm
from django.shortcuts import render, redirect
from django.contrib.auth import login, authenticate
from django.contrib.auth.models import User
from django.contrib import messages
from django.urls import reverse_lazy
from django.contrib.auth.views import PasswordResetView, PasswordResetConfirmView
from .forms import CustomPasswordResetForm, CustomSetPasswordForm
from django.views.decorators.cache import never_cache

# Signup
# -------------------------------
def signup(request):
    MANAGER_SECRET_CODE = "SECRET123" 

    if request.user.is_authenticated:
        return redirect('staff:dashboard')

    if request.method == 'POST':
        full_name = request.POST.get('full_name', '').strip()
        email = request.POST.get('email', '').strip()
        password = request.POST.get('password', '')
        password2 = request.POST.get('password2', '')
        role = request.POST.get('role', 'staff')
        manager_code = request.POST.get('manager_code', '').strip()

        if not full_name.replace(' ', '').isalpha():
            messages.error(request, "Full Name must contain only letters and spaces.")
        elif error := validate_password(password):
            messages.error(request, error)
        elif password != password2:
            messages.error(request, "Passwords do not match.")
        elif User.objects.filter(email=email).exists():
            messages.error(request, "Email already registered.")
        elif role == 'manager' and manager_code != MANAGER_SECRET_CODE:
            messages.error(request, "Invalid manager code.")
        else:
            # Staff requires manager approval, manager auto-approved
            is_active = True if role == 'manager' else False
            is_approved = True if role == 'manager' else False

            user = User.objects.create_user(
                username=email,
                email=email,
                password=password,
                first_name=full_name,
                is_active=is_active
            )
            Staff.objects.create(
                user=user,
                name=full_name,
                email=email,
                role=role,
                is_approved=is_approved
            )

            if role == 'manager':
                messages.success(request, "Manager account created successfully!")
            else:
                messages.success(request, "Signup successful! Manager approval required.")
            return redirect('staff:login')

    return render(request, 'signup.html')
# -------------------------------
# Login
@never_cache
# -------------------------------
def user_login(request):
    next_url = request.GET.get('next', '')

    if request.user.is_authenticated:
        # Redirect to dashboard if already logged in
        return redirect(next_url or 'staff:dashboard')

    if request.method == 'POST':
        email = request.POST.get('email', '').strip()
        password = request.POST.get('password', '')

        try:
            user_obj = User.objects.get(email=email)
        except User.DoesNotExist:
            messages.error(request, "Invalid email or password.")
            return render(request, 'login.html')

        if not user_obj.is_active:
            messages.error(request, "Your account is not activated by manager yet.")
            return render(request, 'login.html')

        user = authenticate(request, username=user_obj.username, password=password)
        if user:
            login(request, user)
            return redirect(next_url or 'staff:dashboard')

        messages.error(request, "Invalid email or password.")

    return render(request, 'login.html')

# -------------------------------
# Logout
# -------------------------------
@login_required(login_url='staff:login')
def user_logout(request):
    logout(request)
    return redirect('staff:login')

from django.contrib.auth.decorators import login_required

# ---------------- Staff Cleaning Dashboard ----------------
@login_required(login_url='staff:login')
def staff_cleaning_dashboard(request):
    staff = Staff.objects.get(user=request.user)
    if staff.role != 'staff':
        messages.error(request, "Access denied.")
        return redirect('staff:dashboard')

    entries = CleaningEntry.objects.filter(staff=staff).order_by('-date')

    if request.method == 'POST':
        form = CleaningEntryForm(request.POST)
        if form.is_valid():
            cleaning_entry = form.save(commit=False)
            cleaning_entry.staff = staff
            cleaning_entry.save()
            messages.success(request, "Cleaning activity added successfully!")
            return redirect('staff:staff_cleaning_dashboard')
    else:
        form = CleaningEntryForm()

    return render(request, 'staff_dashboard.html', {
        'entries': entries,
        'form': form
    })
# ---------------- Manager Cleaning Approval ----------------
@login_required(login_url='staff:login')
def manager_cleaning_dashboard(request):
    manager = Staff.objects.get(user=request.user)
    if manager.role != 'manager':
        messages.error(request, "Access denied.")
        return redirect('staff:dashboard')

    pending_entries = CleaningEntry.objects.filter(is_completed=False).order_by('date')

    if request.method == 'POST':
        entry_id = request.POST.get('entry_id')
        action = request.POST.get('action')
        entry = get_object_or_404(CleaningEntry, id=entry_id)
        if action == 'approve':
            entry.is_completed = True
            entry.save()
            messages.success(request, f"{entry.staff.name}'s entry approved!")
        elif action == 'reject':
            entry.delete()
            messages.warning(request, f"{entry.staff.name}'s entry rejected!")
        return redirect('staff:manager_cleaning_dashboard')

    return render(request, 'manager_dashboard.html', {
        'pending_entries': pending_entries
    })

# -------------------------------
@login_required
def approve_staff(request, staff_id):
    current_staff = get_object_or_404(Staff, user=request.user)
    if current_staff.role != "manager":
        messages.error(request, "You don't have permission.")
        return redirect("staff:dashboard")

    staff = get_object_or_404(Staff, id=staff_id)
    staff.is_approved = True

    if staff.user:
        staff.user.is_active = True
        staff.user.save()

    staff.save()
    messages.success(request, f"{staff.name} approved successfully. Assign shift now.")
    return redirect("staff:assign_shift", staff_id=staff.id)


# ----------------------------
# REJECT STAFF
# ----------------------------

@login_required
def reject_staff(request, staff_id):
    current_staff = get_object_or_404(Staff, user=request.user)
    if current_staff.role != "manager":
        messages.error(request, "You don't have permission.")
        return redirect("staff:dashboard")

    staff = get_object_or_404(Staff, id=staff_id)

    # ✅ Permanently delete staff & linked user
    if staff.user:
        staff.user.delete()  # Delete Django user
    staff.delete()  # Delete Staff record

    messages.warning(request, f"{staff.name} has been removed from the system.")
    return redirect("staff:dashboard")
# -----------------------------------
# Assign Shift
# -----------------------------------
def assign_shift(request, staff_id):
    current_staff = get_object_or_404(Staff, user=request.user)
    if current_staff.role != "manager":
        messages.error(request, "You don't have permission.")
        return redirect("staff:dashboard")

    staff = get_object_or_404(Staff, id=staff_id)

    if request.method == "POST":
        shift_start_str = request.POST.get("shift_start")
        shift_end_str = request.POST.get("shift_end")
        try:
            staff.shift_start = datetime.strptime(shift_start_str, "%H:%M").time() if shift_start_str else None
            staff.shift_end = datetime.strptime(shift_end_str, "%H:%M").time() if shift_end_str else None
            staff.save()
            messages.success(request, f"Shift assigned to {staff.name}.")
            return redirect("staff:dashboard")
        except ValueError:
            messages.error(request, "Invalid time format. Use HH:MM.")

    return render(request, "assign_shift.html", {"staff": staff})

@login_required
def staff_shift_management(request):
    # Only managers allowed
    current_staff = get_object_or_404(Staff, user=request.user)
    if current_staff.role != 'manager':
        messages.error(request, "You don't have permission.")
        return redirect('staff:dashboard')

    staff_list = Staff.objects.all()

    if request.method == "POST":
        action = request.POST.get("action")
        staff_id = request.POST.get("staff_id")
        staff_member = get_object_or_404(Staff, id=staff_id)

        if action == "update_shift":
            shift_start = request.POST.get("shift_start")
            shift_end = request.POST.get("shift_end")
            try:
                staff_member.shift_start = datetime.strptime(shift_start, "%H:%M").time() if shift_start else None
                staff_member.shift_end = datetime.strptime(shift_end, "%H:%M").time() if shift_end else None
                staff_member.save()
                messages.success(request, f"{staff_member.name}'s shift updated successfully.")

                # ---------------- Recalculate today's attendance ----------------
                today = date.today()
                attendances = Attendance.objects.filter(staff=staff_member, date=today)
                for attendance in attendances:
                    total_worked = timedelta()
                    sessions = attendance.sessions.all()
                    for s in sessions:
                        if s.in_time:
                            dt_in = datetime.combine(today, s.in_time)
                            dt_out = datetime.combine(today, s.out_time) if s.out_time else datetime.now()

                            # Clamp to updated shift
                            if staff_member.shift_start and staff_member.shift_end:
                                shift_start_dt = datetime.combine(today, staff_member.shift_start)
                                shift_end_dt = datetime.combine(today, staff_member.shift_end)
                                dt_in = max(dt_in, shift_start_dt)
                                dt_out = min(dt_out, shift_end_dt)

                            if dt_out > dt_in:
                                total_worked += dt_out - dt_in

                    # Optionally store total_worked in Attendance model if field exists
                    # attendance.total_worked = total_worked
                    # attendance.save()

            except ValueError:
                messages.error(request, "Invalid time format. Use HH:MM.")

        elif action == "delete_staff":
            staff_member.delete()
            messages.success(request, f"{staff_member.name} deleted successfully.")

        return redirect('staff:staff_shift_management')

    return render(request, 'staff_shift_management.html', {'staff_list': staff_list}) 
# -----------------------------------
# Password Reset Confirm
# -----------------------------------
class CustomPasswordResetConfirmView(PasswordResetConfirmView):
    template_name = 'password_reset_confirm.html'
    success_url = reverse_lazy('staff:login')  

    def form_valid(self, form):
        password = form.cleaned_data.get('new_password1')
        if error := validate_password(password):
            messages.error(self.request, error)
            return self.form_invalid(form)
        form.save()
        messages.success(self.request, "Password reset successful! You can login now.")
        return super().form_valid(form)

class CustomPasswordResetView(auth_views.PasswordResetView):
    template_name = 'password_reset.html'
    form_class = CustomPasswordResetForm
    email_template_name = 'password_reset_email.html'
    subject_template_name = 'password_reset_subject.txt'
    success_url = reverse_lazy('password_reset_done')   
# -------------------------------
# Home
# -------------------------------
@login_required
def home(request):
    today = now().date()
    return render(request, 'home.html', {'today': today})

# -------------------------------
# Helper Function to format timedelta
# -------------------------------
def format_duration(td):
    total_minutes = int(td.total_seconds() // 60)
    hours, minutes = divmod(total_minutes, 60)
    if hours and minutes:
        return f"{hours}h {minutes}m"
    elif hours:
        return f"{hours}h"
    return f"{minutes}m"
@never_cache
@login_required(login_url='/staff/login/')
def dashboard(request):
    today = now().date()
    user = request.user

    # ---------------- STAFF FETCH ----------------
    try:
        staff = Staff.objects.get(user=user)
        role = staff.role
    except Staff.DoesNotExist:
        staff = None
        role = 'staff'

    # Only include approved staff in main report
    staff_list = Staff.objects.filter(is_approved=True)

    # ---------------- SUMMARY INIT ----------------
    report_data = []
    grand_scount = grand_depfee = grand_serfee = grand_total = grand_cash = grand_gpay = 0

    # ---------------- STAFF WORK & CLEANING SUMMARY ----------------
    for s in staff_list:
        entries = WorkEntry.objects.filter(staff=s, date=today)

        scount = entries.count()
        depfee = entries.aggregate(Sum('bank_charge'))['bank_charge__sum'] or 0
        serfee = entries.aggregate(Sum('service_charge'))['service_charge__sum'] or 0
        total = depfee + serfee

        # Split cash & gpay totals correctly
        cash = entries.filter(payment_method='cash').aggregate(
            total_cash=Sum('bank_charge') + Sum('service_charge')
        )['total_cash'] or 0

        gpay = entries.filter(payment_method='gpay').aggregate(
            total_gpay=Sum('bank_charge') + Sum('service_charge')
        )['total_gpay'] or 0

        # ✅ Mark cleaning_done if any cleaning is approved & completed today
        cleaning_done = CleaningEntry.objects.filter(
            staff=s, date=today,  is_approved=True
        ).exists()

        # Update grand totals
        grand_scount += scount
        grand_depfee += depfee
        grand_serfee += serfee
        grand_total += total
        grand_cash += cash
        grand_gpay += gpay

        # Append Staff Summary
        report_data.append({
            'staff_obj': s,
            'staff_name': s.name,
            'role': s.role,
            'shift_start': s.shift_start,
            'shift_end': s.shift_end,
            'scount': scount,
            'depfee': depfee,
            'serfee': serfee,
            'total': total,
            'cash': cash,
            'gpay': gpay,
            'cleaning_done': cleaning_done,  # ✅ will show green tick
            'is_approved': s.is_approved,
        })

    # ---------------- TOP PERFORMER ----------------
    best_staff = None
    if report_data:
        best_staff = max(report_data, key=lambda x: x['serfee'])
        if best_staff['serfee'] == 0:
            best_staff = None

    # ---------------- MANAGER SECTION ----------------
    pending_staff = Staff.objects.filter(is_approved=False) if role == 'manager' else None

    total_expenses = 0
    recent_expenses = []
    if role == 'manager':
        recent_expenses = Expense.objects.filter(date=today).order_by('-date')
        total_expenses = recent_expenses.aggregate(total=Sum('amount'))['total'] or 0

    # ---------------- CONTEXT ----------------
    context = {
        'today': today,
        'role': role,
        'pending_staff': pending_staff,
        'report_data': report_data,
        'grand_scount': grand_scount,
        'grand_depfee': grand_depfee,
        'grand_serfee': grand_serfee,
        'grand_total': grand_total,
        'grand_cash': grand_cash,
        'grand_gpay': grand_gpay,
        'total_expenses': total_expenses,
        'recent_expenses': recent_expenses,
        'best_staff': best_staff,
    }

    return render(request, 'dashboard.html', context)
# ---------------------- Check In ----------------------
@login_required
def check_in(request, staff_id):
    current_staff = get_object_or_404(Staff, user=request.user)

    # Manager or self only
    if current_staff.role != 'manager' and current_staff.id != staff_id:
        messages.error(request, "You can't check in for other staff.")
        return redirect('staff:attendance_list')

    today = date.today()
    staff = get_object_or_404(Staff, id=staff_id) 
    attendance, _ = Attendance.objects.get_or_create(staff=staff, date=today)
    last_session = attendance.sessions.last()

    if last_session and last_session.out_time is None:
        messages.error(request, f"{staff.name} already checked in.")
    else:
        WorkSession.objects.create(attendance=attendance, in_time=datetime.now().time())
        messages.success(request, f"{staff.name} checked in.")

    return redirect('staff:attendance_list')

# ---------------------- Check Out ----------------------
@login_required
def check_out(request, staff_id):
    current_staff = get_object_or_404(Staff, user=request.user)

    # Manager or self only
    if current_staff.role != 'manager' and current_staff.id != staff_id:
        messages.error(request, "You can't check out for other staff.")
        return redirect('staff:attendance_list')

    today = date.today()
    staff = get_object_or_404(Staff, id=staff_id)
    attendance = get_object_or_404(Attendance, staff=staff, date=today)
    last_session = attendance.sessions.last()

    if last_session and last_session.out_time is None:
        last_session.out_time = datetime.now().time()
        last_session.save()
        messages.success(request, f"{staff.name} checked out.")
    else:
        messages.error(request, f"{staff.name} has no active session to check out.")

    return redirect('staff:attendance_list')

# ---------------------- Helpers ----------------------
def format_duration(td):
    if not td:
        return "—"
    total_seconds = int(td.total_seconds())
    hours = total_seconds // 3600
    minutes = (total_seconds % 3600) // 60
    return f"{hours}h {minutes}m"

def sum_sessions(sessions, staff, date_ref):
    """Sum all sessions → actual punch times (no clamping)."""
    total_worked = timedelta()
    for s in sessions:
        if s.in_time:
            dt_in = datetime.combine(date_ref, s.in_time)
            dt_out = datetime.combine(date_ref, s.out_time) if s.out_time else datetime.now()
            if dt_out > dt_in:
                total_worked += dt_out - dt_in
    return total_worked

def calculate_status(total_worked, shift_start, shift_end):
    """Compare worked vs shift duration → return status."""
    if shift_start and shift_end:
        shift_duration = datetime.combine(date.today(), shift_end) - datetime.combine(date.today(), shift_start)
        diff = total_worked - shift_duration
        if diff.total_seconds() > 0:
            return True, f"+{format_duration(diff)} (extra)"
        elif diff.total_seconds() < 0:
            return False, f"-{format_duration(-diff)} (short)"
        else:
            return True, "On Time"
    else:
        return None, "—"
    
# ---------------------- Attendance List ----------------------
def attendance_list(request):
    try:
        current_staff = Staff.objects.get(user=request.user)
    except Staff.DoesNotExist:
        messages.error(request, "Staff profile not found. Contact admin.")
        return redirect('staff:dashboard')

    today = date.today()
    staff_list = Staff.objects.all() if current_staff.role == 'manager' else [current_staff]

    attendance_with_validity = []

    for staff in staff_list:
        attendance, _ = Attendance.objects.get_or_create(staff=staff, date=today)
        sessions = attendance.sessions.all()
        last_session = sessions.last() if sessions.exists() else None

        # ---------------- Total Worked ----------------
        total_worked = sum_sessions(sessions, staff, today)

        # ---------------- Extra / Short ----------------
        is_valid, status_text = calculate_status(total_worked, staff.shift_start, staff.shift_end)

        # ---------------- Display Total ----------------
        total_worked_display = format_duration(total_worked) if sessions.exists() else "—"
        if not sessions.exists():
            is_valid = False
            status_text = "—"
        # ---------------- Button Color ----------------
        button_class = "btn-success" if is_valid else "btn-danger"

        attendance_with_validity.append({
            'staff': staff,
            'attendance': attendance,
            'sessions': sessions,
            'last_session': last_session,
            'total_worked': total_worked_display,
            'is_valid': is_valid,
            'status': status_text,
            'button_class': button_class
        })

    return render(request, 'attendance_list.html', {
        'attendance_with_validity': attendance_with_validity,
        'today': today,
        'current_staff': current_staff
    })
# ---------------------- Attendance Report ----------------------
def attendance_report(request):
    current_staff = Staff.objects.get(user=request.user)    
    # Date range
    from_date_str = request.GET.get("start_date")
    to_date_str = request.GET.get("end_date")
    if from_date_str and to_date_str:
        from_date = datetime.strptime(from_date_str, "%Y-%m-%d").date()
        to_date = datetime.strptime(to_date_str, "%Y-%m-%d").date()
    else:
        from_date = to_date = date.today()
    # Staff list
    if current_staff.role == 'manager':
        staff_list = Staff.objects.all()
        staff_id = request.GET.get("staff_id")
        if staff_id:
            staff_list = Staff.objects.filter(id=staff_id)
    else:
        staff_list = [current_staff]

    daily_report = []

    single_date = from_date 
    while single_date <= to_date:
        any_attendance = False

        for staff in staff_list:
            attendance = Attendance.objects.filter(staff=staff, date=single_date).first()
            sessions = attendance.sessions.all() if attendance else []

            if sessions:
                any_attendance = True
                first_in = sessions.order_by('in_time').first().in_time
                last_out = sessions.order_by('out_time').last().out_time
                total_worked = sum_sessions(sessions, staff, single_date)
                is_valid, status_text = calculate_status(total_worked, staff.shift_start, staff.shift_end)
                worked_display = format_duration(total_worked)
                holiday = False

                daily_report.append({
                    "staff": staff,
                    "date": single_date,
                    "first_in": first_in,
                    "last_out": last_out,
                    "worked": worked_display,
                    "status": status_text,
                    "holiday": holiday,
                    "is_valid": is_valid,
                })

        # If no staff had attendance → append holiday row
        if not any_attendance:
            daily_report.append({
                "staff": None,
                "date": single_date,
                "first_in": None,
                "last_out": None,
                "worked": "—",
                "status": "Holiday",
                "holiday": True,
                "is_valid": None,
            })

        single_date += timedelta(days=1)

    return render(request, "attendance_report.html", {
        "daily_report": daily_report,
        "staff_list": Staff.objects.all() if current_staff.role == 'manager' else [current_staff],
        "selected_staff": request.GET.get("staff_id", "") if current_staff.role == "manager" else current_staff.id,
        "start_date": from_date,
        "end_date": to_date,
        "current_staff": current_staff,
    })
# ---------------- Helper Function ----------------
def format_timedelta(td):
    """Format a timedelta into 'Hh Mm' string"""
    if not td:
        return "0h 0m"
    total_seconds = int(td.total_seconds())
    hours = total_seconds // 3600
    minutes = (total_seconds % 3600) // 60
    return f"{hours}h {minutes}m"

# ---------------- View ----------------
from django.contrib.auth.decorators import login_required
import time
from datetime import datetime, timedelta
from decimal import Decimal
from django.db import connection
from django.shortcuts import render, redirect, get_object_or_404
from django.utils.timezone import now
from django.contrib import messages
from django.apps import apps
import re

from .models import Staff, Service, Attendance, WorkEntry

# =====================================================
# ADD WORK ENTRY VIEW
# =====================================================
@login_required
def add_work_entry(request):
    start_time = time.time()
    connection.queries.clear()  # ✅ safely reset query log

    current_staff = get_object_or_404(Staff, user=request.user)
    service_list = Service.objects.all()
    today = now().date()
    work_times = {}

    # Staff selection logic
    if current_staff.role == 'manager':
        staff_list = Staff.objects.all()
    else:
        staff_list = [current_staff]

    # Calculate today's worked time for each staff
    for staff in staff_list:
        attendance_qs = Attendance.objects.filter(staff=staff, date=today)
        total_worked = timedelta()
        for att in attendance_qs:
            for s in att.sessions.all():
                dt_in = datetime.combine(att.date, s.in_time)
                dt_out = datetime.combine(att.date, s.out_time or datetime.now().time())
                total_worked += dt_out - dt_in
        work_times[staff.id] = format_timedelta(total_worked)

    # Handle POST request — Create Work Entry
    if request.method == 'POST':
        staff_id = request.POST.get('staff')
        if current_staff.role != 'manager':
            staff_id = current_staff.id  # Normal staff can only add for themselves

        service_id = request.POST.get('service')
        description = request.POST.get('description')
        name = request.POST.get('name')
        phone = request.POST.get('phone')
        address = request.POST.get('address')
        bank_charge = Decimal(request.POST.get('bank_charge') or 0)
        service_charge = Decimal(request.POST.get('service_charge') or 0)
        payment_method = request.POST.get('payment_method', 'cash')

        # Generate next daily entry number
        last_entry = WorkEntry.objects.filter(date=today).order_by('-daily_entry_number').first()
        daily_entry_number = last_entry.daily_entry_number + 1 if last_entry else 1

        WorkEntry.objects.create(
            staff_id=staff_id,
            service_id=service_id,
            date=today,
            description=description,
            name=name,
            phone=phone,
            address=address,
            bank_charge=bank_charge,
            service_charge=service_charge,
            daily_entry_number=daily_entry_number,
            payment_method=payment_method
        )

        messages.success(request, "Work entry added successfully!")

        # -----------------------------
        # Debug info POST
        # -----------------------------
        exec_time = time.time() - start_time
        total_queries = len(connection.queries)
        print(f"[add_work_entry] Execution time: {exec_time:.4f} sec")
        print(f"[add_work_entry] DB queries executed: {total_queries}")

        # Print touched models only
        model_hits = []
        for q in connection.queries:
            sql = q.get("sql", "")
            match = re.search(r'FROM\s+"?(\w+)"?', sql, re.IGNORECASE)
            if match:
                table_name = match.group(1)
                for m in apps.get_models():
                    if m._meta.db_table == table_name and m.__name__ not in model_hits:
                        model_hits.append(m.__name__)
        print(f"[add_work_entry] Models hit: {', '.join(model_hits)}")

        return redirect('staff:work_entries')

    # -----------------------------
    # Debug info GET

    #     -----------------------------
    exec_time = time.time() - start_time
    total_queries = len(connection.queries)
    print(f"[add_work_entry] Execution time: {exec_time:.4f} sec")
    print(f"[add_work_entry] DB queries executed: {total_queries}")

    model_hits = []
    for q in connection.queries:
        sql = q.get("sql", "")
        match = re.search(r'FROM\s+"?(\w+)"?', sql, re.IGNORECASE)
        if match:
            table_name = match.group(1)
            for m in apps.get_models():
                if m._meta.db_table == table_name and m.__name__ not in model_hits:
                    model_hits.append(m.__name__)
    print(f"[add_work_entry] Models hit: {', '.join(model_hits)}")

    return render(request, 'add_work_entry.html', {
        'staff_list': staff_list,
        'service_list': service_list,
        'work_times': work_times,
        'today': today,
        'current_staff': current_staff
    })
# =====================================================
# WORK ENTRIES VIEW
# =====================================================
@login_required
def work_entries(request):
    start_time = time.time()
    connection.queries.clear()  # ✅ safe reset

    today = now().date()

    # Try to get Staff object
    try:
        current_staff = Staff.objects.get(user=request.user)
    except Staff.DoesNotExist:
        messages.error(request, "Staff profile not found. Contact admin.")
        return redirect('staff:dashboard')

    # Manager vs Normal staff logic
    if current_staff.role == 'manager':
        entries = WorkEntry.objects.filter(date=today)
    else:
        entries = WorkEntry.objects.filter(date=today, staff=current_staff)

    # Add total for each entry
    entries_with_total = []
    for e in entries:
        total = (e.bank_charge or 0) + (e.service_charge or 0)
        entries_with_total.append({
            "entry": e,
            "total": total
        })

    # -----------------------------
    # Debug info
    # -----------------------------
    exec_time = time.time() - start_time
    total_queries = len(connection.queries)
    print(f"[work_entries] Execution time: {exec_time:.4f} sec")
    print(f"[work_entries] DB queries executed: {total_queries}")

    model_hits = []
    for q in connection.queries:
        sql = q.get("sql", "")
        match = re.search(r'FROM\s+"?(\w+)"?', sql, re.IGNORECASE)
        if match:
            table_name = match.group(1)
            for m in apps.get_models():
                if m._meta.db_table == table_name and m.__name__ not in model_hits:
                    model_hits.append(m.__name__)
    print(f"[work_entries] Models hit: {', '.join(model_hits)}")

    return render(request, "staff/work_entries.html", {
        "today": today,
        "entries_with_total": entries_with_total,
        "current_staff": current_staff,
    })

@login_required
def edit_work_entry(request, entry_id):
    entry = get_object_or_404(WorkEntry, id=entry_id)
    current_staff = get_object_or_404(Staff, user=request.user)
    service_list = Service.objects.all()

    # Staff selection restriction
    if current_staff.role == 'manager':
        staff_list = Staff.objects.all()
    else:
        staff_list = [entry.staff]

    if request.method == 'POST':
        if current_staff.role == 'manager':
            entry.staff_id = request.POST.get('staff')

        entry.service_id = request.POST.get('service')
        entry.description = request.POST.get('description')
        entry.name = request.POST.get('name')
        entry.phone = request.POST.get('phone')
        entry.address = request.POST.get('address')
        entry.bank_charge = Decimal(request.POST.get('bank_charge') or 0)
        entry.service_charge = Decimal(request.POST.get('service_charge') or 0)
        entry.save()
        messages.success(request, "Work entry updated successfully!")
        return redirect('staff:work_entries')

    return render(request, 'edit_work_entry.html', {
        'entry': entry,
        'staff_list': staff_list,
        'service_list': service_list,
        'current_staff': current_staff
    })

@login_required
def delete_work_entry(request, entry_id):
    entry = get_object_or_404(WorkEntry, id=entry_id)
    current_staff = get_object_or_404(Staff, user=request.user)

    if current_staff.role != 'manager' and entry.staff != current_staff:
        messages.error(request, "You cannot delete this entry.")
        return redirect('staff:work_entries')

    today = entry.date 
    entry.delete()

    # Recalculate daily_entry_number
    today_entries = WorkEntry.objects.filter(date=today).order_by('daily_entry_number')
    for idx, e in enumerate(today_entries, start=1):
        e.daily_entry_number = idx
        e.save()

    messages.success(request, "Work entry deleted successfully!")
    return redirect('staff:work_entries')

@login_required
def work_entries(request):
    current_staff = get_object_or_404(Staff, user=request.user)
    today = now().date()


    if current_staff.role == 'manager':
        entries = WorkEntry.objects.filter(date=today).order_by('daily_entry_number')
    else:
        entries = WorkEntry.objects.filter(date=today, staff=current_staff).order_by('daily_entry_number')

    entries_with_total = []
    for e in entries:
        total = (e.bank_charge or 0) + (e.service_charge or 0)
        entries_with_total.append({
            "entry": e,
            "total": total
        })

    # correct template name + path
    return render(request, 'work_entries.html', {
        "entries_with_total": entries_with_total,
        "today": today
    })

@login_required
def print_single_work_entry(request, entry_id):
    entry = get_object_or_404(WorkEntry, id=entry_id)
    current_staff = get_object_or_404(Staff, user=request.user)

    if current_staff.role != 'manager' and entry.staff != current_staff:
        messages.error(request, "You cannot access this entry.")
        return redirect('staff:work_entries')

    return render(request, 'print_work_entry.html', {'entry': entry})

@login_required
def toggle_work_status(request, entry_id):
    entry = get_object_or_404(WorkEntry, id=entry_id)
    current_staff = get_object_or_404(Staff, user=request.user)

    if current_staff.role != 'manager' and entry.staff != current_staff:
        messages.error(request, "You cannot change this entry.")
        return redirect('staff:work_entries')

    entry.is_done = not entry.is_done
    entry.save()
    return redirect('staff:work_entries')

@login_required
def work_summary(request):
    current_staff = get_object_or_404(Staff, user=request.user)

    from_date_str = request.GET.get('from_date')
    to_date_str = request.GET.get('to_date')
    staff_id = request.GET.get('staff')

    from_date = parse_date(from_date_str) if from_date_str else now().date()
    to_date = parse_date(to_date_str) if to_date_str else now().date()

    # Staff filter
    if current_staff.role == 'manager':
        staff_list = Staff.objects.all()
        if staff_id:
            entries = WorkEntry.objects.filter(
                staff_id=staff_id,
                date__range=(from_date, to_date)
            ).order_by('date', 'daily_entry_number')
        else:
            entries = WorkEntry.objects.filter(
                date__range=(from_date, to_date)
            ).order_by('date', 'daily_entry_number')
    else:
        entries = WorkEntry.objects.filter(
            staff=current_staff,
            date__range=(from_date, to_date)
        ).order_by('date', 'daily_entry_number')
        staff_list = []

    return render(request, 'work_summary.html', {
        'entries': entries,
        'from_date': from_date,
        'to_date': to_date,
        'staff_list': staff_list,
        'selected_staff': int(staff_id) if staff_id else None,
        'current_staff': current_staff,
    })
class CustomPasswordResetConfirmView(PasswordResetConfirmView):
    template_name = 'set_new_password.html'
    form_class = CustomSetPasswordForm
    success_url = reverse_lazy('staff:password_reset_complete')

# ---------------- Utility Function ----------------
def get_or_create_staff(user):
    """Ensure the logged-in user has a Staff profile"""
    staff, created = Staff.objects.get_or_create(
        user=user,
        defaults={"name": user.username, "email": user.email}
    )
    return staff
# Helper function to get or create staff object
def get_or_create_staff(user):
    staff, created = Staff.objects.get_or_create(user=user)
    return staff

# ---------------- Staff Cleaning List ----------------
def get_or_create_staff(user):
    """Ensure the logged-in user has a Staff profile"""
    staff, created = Staff.objects.get_or_create(
        user=user,
        defaults={"name": user.username, "email": user.email}
    )
    return staff


class StaffCleaningListView(LoginRequiredMixin, ListView):
    model = CleaningEntry
    template_name = 'cleaning_list.html'
    context_object_name = 'activities'

    def get_queryset(self):
        staff = get_or_create_staff(self.request.user)
        qs = CleaningEntry.objects.filter(staff=staff)
        today = date.today()

        from_date = self.request.GET.get("from_date")
        to_date = self.request.GET.get("to_date")

        if from_date and to_date:
            qs = qs.filter(date__range=[from_date, to_date])
        else:
            qs = qs.filter(date=today)

        return qs.order_by("-date")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        staff = get_or_create_staff(self.request.user)

        total_points = CleaningEntry.objects.filter(staff=staff).aggregate(
            total=Sum("points")
        )["total"] or 0

        context.update({
            "from_date": self.request.GET.get("from_date", ""),
            "to_date": self.request.GET.get("to_date", ""),
            "total_points": total_points,
        })
        return context


# ------------------------------ ADD CLEANING ENTRY ------------------------------
class AddCleaningEntryView(LoginRequiredMixin, CreateView):
    model = CleaningEntry
    form_class = CleaningEntryForm
    template_name = 'add_cleaning_entry.html'

    def form_valid(self, form):
        form.instance.staff = get_or_create_staff(self.request.user)
        return super().form_valid(form)

    def get_success_url(self):
        return '/staff/cleaning/'


# ------------------------------ MANAGER APPROVE CLEANING ------------------------------
class ManagerApproveCleaningView(LoginRequiredMixin, ListView):
    model = CleaningEntry
    template_name = 'approve_cleaning.html'
    context_object_name = 'activities'

    def get_queryset(self):
        qs = CleaningEntry.objects.all().order_by('date')
        today = date.today()
        from_date = self.request.GET.get("from_date")
        to_date = self.request.GET.get("to_date")

        if from_date and to_date:
            qs = qs.filter(date__range=[from_date, to_date])
        else:
            qs = qs.filter(date=today)
        return qs

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        qs = self.get_queryset()

        totals = (
            qs.filter(is_approved=True)
            .values("staff__name")
            .annotate(total_points=Sum("points"))
            .order_by("staff__name")
        )

        context.update({
            "from_date": self.request.GET.get("from_date", ""),
            "to_date": self.request.GET.get("to_date", ""),
            "activity_choices": CleaningEntry._meta.get_field("activity_type").choices,
            "totals": totals,
        })
        return context

    def post(self, request, *args, **kwargs):
        entry_id = request.POST.get('entry_id')
        if entry_id:
            entry = get_object_or_404(CleaningEntry, id=entry_id)
            
            # ✅ Ensure activity_type is not null
            activity_type = request.POST.get('activity_type')
            if not activity_type:
                activity_type = "General Cleaning"  # Default if not provided

            entry.activity_type = activity_type
            entry.description = request.POST.get('description', '')  # Avoid null
            entry.points = int(request.POST.get('points', 0))
            entry.is_approved = True
            entry.save()

        return redirect('/staff/cleaning/approve/')



# -----------------------------------
# Expense List (Admin Only)
# -----------------------------------

# -----------------------------------
# Expense List (Admin Only)
# -----------------------------------
@login_required
def expense_list(request):
    try:
        current_staff = Staff.objects.get(user=request.user)
    except Staff.DoesNotExist:
        messages.error(request, "Staff profile not found.")
        return redirect('staff:dashboard')

    if current_staff.role != "manager":
        messages.error(request, "You don't have permission to view expenses.")
        return redirect('staff:dashboard')

    # Date range filter
    from_date = request.GET.get('from_date')
    to_date = request.GET.get('to_date')

    if from_date and to_date:
        expenses = Expense.objects.filter(date__range=[from_date, to_date]).order_by('-date')
    elif from_date:
        expenses = Expense.objects.filter(date__gte=from_date).order_by('-date')
    elif to_date:
        expenses = Expense.objects.filter(date__lte=to_date).order_by('-date')
    else:
        # Default → show today's expenses
        expenses = Expense.objects.filter(date=now().date()).order_by('-date')

    total = sum(e.amount for e in expenses)

    return render(request, 'expense_list.html', {
        'expenses': expenses,
        'total': total,
        'today': now().date(),
        'from_date': from_date,
        'to_date': to_date,
    })


# -----------------------------------
# Add Expense (Admin Only)
# -----------------------------------
@login_required
def expense_add(request):
    try:
        current_staff = Staff.objects.get(user=request.user)
    except Staff.DoesNotExist:
        messages.error(request, "Staff profile not found.")
        return redirect('staff:dashboard')

    if current_staff.role != "manager":
        messages.error(request, "You don't have permission to add expenses.")
        return redirect('staff:dashboard')

    if request.method == 'POST':
        form = ExpenseForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Expense added successfully!")
            return redirect('staff:expense_list')
    else:
        form = ExpenseForm()

    return render(request, 'expense_add.html', {
        'form': form
    })


# -----------------------------------
# Delete Expense (Admin Only)
# -----------------------------------
@login_required
def delete_expense(request, expense_id):
    try:
        current_staff = Staff.objects.get(user=request.user)
    except Staff.DoesNotExist:
        messages.error(request, "Staff profile not found.")
        return redirect('staff:dashboard')

    if current_staff.role != "manager":
        messages.error(request, "You don't have permission to delete expenses.")
        return redirect('staff:dashboard')

    expense = get_object_or_404(Expense, id=expense_id)
    expense.delete()
    messages.success(request, "Expense deleted successfully.")
    return redirect('staff:expense_list')