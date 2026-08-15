
from django.contrib import admin
from .models import Department, Role, Employee, Project, Attendance, LeaveRequest


@admin.register(Department)
class DepartmentAdmin(admin.ModelAdmin):
    list_display = ('name', 'location', 'created_at')
    search_fields = ('name',)


@admin.register(Role)
class RoleAdmin(admin.ModelAdmin):
    list_display = ('title', 'level')
    list_filter = ('level',)


@admin.register(Employee)
class EmployeeAdmin(admin.ModelAdmin):
    list_display = ('user', 'department', 'role', 'hire_date', 'is_active')
    list_filter = ('department', 'role', 'is_active')
    search_fields = ('user__username', 'user__first_name', 'user__last_name')


@admin.register(Project)
class ProjectAdmin(admin.ModelAdmin):
    list_display = ('name', 'department', 'status', 'deadline')
    list_filter = ('status', 'department')
    filter_horizontal = ('members',)


@admin.register(Attendance)
class AttendanceAdmin(admin.ModelAdmin):
    list_display = ('employee', 'date', 'status', 'check_in', 'check_out')
    list_filter = ('status', 'date')


@admin.register(LeaveRequest)
class LeaveRequestAdmin(admin.ModelAdmin):
    list_display = ('employee', 'start_date', 'end_date', 'status')
    list_filter = ('status',)
    actions = ['approve_requests', 'reject_requests']

    @admin.action(description='Approve selected leave requests')
    def approve_requests(self, request, queryset):
        queryset.update(status='approved')

    @admin.action(description='Reject selected leave requests')
    def reject_requests(self, request, queryset):
        queryset.update(status='rejected')