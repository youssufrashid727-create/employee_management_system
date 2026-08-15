
from rest_framework import viewsets
from .models import Department, Role, Employee, Project, Attendance, LeaveRequest
from .serializers import (
    DepartmentSerializer, RoleSerializer, EmployeeSerializer,
    EmployeeReadSerializer, ProjectSerializer, AttendanceSerializer,
    LeaveRequestSerializer,
)
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAdminUser
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect
from django.utils import timezone
from django.contrib import messages


class DepartmentViewSet(viewsets.ModelViewSet):
    queryset = Department.objects.all()
    serializer_class = DepartmentSerializer


class RoleViewSet(viewsets.ModelViewSet):
    queryset = Role.objects.all()
    serializer_class = RoleSerializer


class ProjectViewSet(viewsets.ModelViewSet):
    queryset = Project.objects.all()
    serializer_class = ProjectSerializer

class AttendanceViewSet(viewsets.ModelViewSet):
    queryset = Attendance.objects.all()
    serializer_class = AttendanceSerializer

class LeaveRequestViewSet(viewsets.ModelViewSet):
    queryset = LeaveRequest.objects.all()
    serializer_class = LeaveRequestSerializer

    @action(detail=True, methods=['post'], permission_classes=[IsAdminUser])
    def approve(self, request, pk=None):
        leave_request = self.get_object()
        leave_request.status = 'approved'
        leave_request.save()
        serializer = self.get_serializer(leave_request)
        return Response(serializer.data)

    @action(detail=True, methods=['post'], permission_classes=[IsAdminUser])
    def reject(self, request, pk=None):
        leave_request = self.get_object()
        leave_request.status = 'rejected'
        leave_request.save()
        serializer = self.get_serializer(leave_request)
        return Response(serializer.data)

class EmployeeViewSet(viewsets.ModelViewSet):
    queryset = Employee.objects.all()

    def get_serializer_class(self):
        if self.action in ('list', 'retrieve'):
            return EmployeeReadSerializer
        return EmployeeSerializer

    @action(detail=True, methods=['get'])
    def attendance(self, request, pk=None):
        employee = self.get_object()
        records = employee.attendance_records.all()
        serializer = AttendanceSerializer(records, many=True)
        return Response(serializer.data)

@login_required
def admin_dashboard(request):
    return render(request, 'admin_dashboard.html')


@login_required
def employee_dashboard(request):
    employee = Employee.objects.filter(user=request.user).first()
    return render(request, 'employee_dashboard.html', {'employee': employee})

@login_required
def post_login_redirect(request):
    if request.user.is_staff:
        return redirect('admin_dashboard')
    return redirect('employee_dashboard')


@login_required
def admin_dashboard(request):
    if not request.user.is_staff:
        return redirect('employee_dashboard')
    pending_leaves = LeaveRequest.objects.filter(status='pending').select_related('employee__user')
    return render(request, 'admin_dashboard.html', {'pending_leaves': pending_leaves})

@login_required
def check_in(request):
    employee = Employee.objects.filter(user=request.user).first()
    if employee:
        today = timezone.now().date()
        attendance, created = Attendance.objects.get_or_create(
            employee=employee,
            date=today,
            defaults={'status': 'present', 'check_in': timezone.now().time()}
        )
        if created:
            messages.success(request, "Checked in successfully.")
        else:
            messages.info(request, "You already checked in today.")
    return redirect('employee_dashboard')

@login_required
def admin_attendance_view(request):
    if not request.user.is_staff:
        return redirect('employee_dashboard')
    records = Attendance.objects.select_related('employee__user').order_by('-date')[:50]
    return render(request, 'admin_attendance.html', {'records': records})

@login_required
def employee_dashboard(request):
    employee = Employee.objects.filter(user=request.user).first()
    return render(request, 'employee_dashboard.html', {'employee': employee})

@login_required
def approve_leave(request, pk):
    if request.user.is_staff:
        leave = LeaveRequest.objects.filter(pk=pk).first()
        if leave:
            leave.status = 'approved'
            leave.save()
    return redirect('admin_dashboard')


@login_required
def reject_leave(request, pk):
    if request.user.is_staff:
        leave = LeaveRequest.objects.filter(pk=pk).first()
        if leave:
            leave.status = 'rejected'
            leave.save()
    return redirect('admin_dashboard')