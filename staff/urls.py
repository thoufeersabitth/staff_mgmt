from django.urls import path
from django.contrib.auth import views as auth_views
from django.contrib.auth.views import PasswordResetView
from . import views
from .forms import CustomPasswordResetForm
from .views import (
    AddCleaningEntryView,
    CustomPasswordResetConfirmView,
    ManagerApproveCleaningView,
    StaffCleaningListView
)

app_name = 'staff'

urlpatterns = [
    # Home & Dashboard
    path('', views.dashboard, name='dashboard'),

    # Authentication
    path('login/', views.user_login, name='login'),
    path('signup/', views.signup, name='signup'),
    path('logout/', views.user_logout, name='logout'),

    # Password Reset Flow
    path(
        'password-reset/',
        PasswordResetView.as_view(
            template_name='password_reset.html',
            form_class=CustomPasswordResetForm,
            email_template_name='password_reset_email.html',
            success_url='/staff/password-reset/done/'
        ),
        name='password_reset'
    ),
    path(
        'password-reset/done/',
        auth_views.PasswordResetDoneView.as_view(
            template_name='password_reset_done.html'
        ),
        name='password_reset_done'
    ),
    path(
        'password-reset-confirm/<uidb64>/<token>/',
        CustomPasswordResetConfirmView.as_view(),
        name='password_reset_confirm'
    ),
    path(
        'password-reset-complete/',
        auth_views.PasswordResetCompleteView.as_view(
            template_name='password_reset_complete.html'
        ),
        name='password_reset_complete'
    ),

    # Staff Approval / Shift Assignment
    path('approve_staff/<int:staff_id>/', views.approve_staff, name='approve_staff'),
    path('assign_shift/<int:staff_id>/', views.assign_shift, name='assign_shift'),
    path('reject_staff/<int:staff_id>/', views.reject_staff, name='reject_staff'),
    path('staff-shift-management/', views.staff_shift_management, name='staff_shift_management'),

    # Attendance Management
    path('attendance/', views.attendance_list, name='attendance_list'),
    path('attendance/check_in/<int:staff_id>/', views.check_in, name='check_in'),
    path('attendance/check_out/<int:staff_id>/', views.check_out, name='check_out'),
    path('attendance/report/', views.attendance_report, name='attendance_report'),

    # Work Entry Management
    path('work_entries/', views.work_entries, name='work_entries'),
    path('work_entries/add/', views.add_work_entry, name='add_work_entry'),
    path('work_entries/edit/<int:entry_id>/', views.edit_work_entry, name='edit_work_entry'),
    path('work_entries/delete/<int:entry_id>/', views.delete_work_entry, name='delete_work_entry'),
    path('work_entries/print/<int:entry_id>/', views.print_single_work_entry, name='print_work_entry'),


    # Work Summary
    path('work_summary/', views.work_summary, name='work_summary'),

        # Cleaning Management
    path('cleaning/', StaffCleaningListView.as_view(), name='cleaning_list'),
    path('cleaning/add/', AddCleaningEntryView.as_view(), name='add_cleaning_entry'),
    path('cleaning/approve/', ManagerApproveCleaningView.as_view(), name='approve_cleaning'),




    path('expenses/', views.expense_list, name='expense_list'),
    path('expenses/add/', views.expense_add, name='expense_add'),
    path('expenses/delete/<int:expense_id>/', views.delete_expense, name='delete_expense'),


]



