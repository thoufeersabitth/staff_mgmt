from datetime import datetime, timedelta
from django.contrib import admin
from .models import Service, Staff, Attendance, WorkSession, WorkEntry

# -------------------
# Staff Admin
# -------------------
class StaffAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'email', 'phone', 'shift_start', 'shift_end')
    search_fields = ('name', 'email', 'phone')

admin.site.register(Staff, StaffAdmin)
class ServiceAdmin(admin.ModelAdmin):
    list_display = ('id', 'name')
    search_fields = ('name',)

admin.site.register(Service, ServiceAdmin)

# -------------------
# Attendance Admin
# -------------------

class AttendanceAdmin(admin.ModelAdmin):
    list_display = ('staff', 'date', 'status', 'total_worked_display')  # rename
    list_filter = ('date', 'status')
    search_fields = ('staff__name',)

    # calculate total worked dynamically
    def total_worked_display(self, obj):
        total = timedelta()
        for session in obj.sessions.all():
            dt_in = datetime.combine(obj.date, session.in_time)
            dt_out = datetime.combine(obj.date, session.out_time or datetime.now().time())
            total += dt_out - dt_in

        hours = int(total.total_seconds() // 3600)
        minutes = int((total.total_seconds() % 3600) // 60)
        return f"{hours}h {minutes}m"
    
    total_worked_display.short_description = "Total Worked"

admin.site.register(Attendance, AttendanceAdmin)

# -------------------
# WorkSession Admin
# -------------------
class WorkSessionAdmin(admin.ModelAdmin):
    list_display = ('attendance', 'in_time', 'out_time')
    list_filter = ('attendance__date',)
    search_fields = ('attendance__staff__name',)

admin.site.register(WorkSession, WorkSessionAdmin)

# -------------------
# WorkEntry Admin
# -------------------
# -------------------
# WorkEntry Admin
# -------------------
class WorkEntryAdmin(admin.ModelAdmin):
    list_display = ('staff', 'service', 'date', 'daily_entry_number', 'payment_method')
    search_fields = ('staff__name', 'service__name', 'name')

admin.site.register(WorkEntry, WorkEntryAdmin)
