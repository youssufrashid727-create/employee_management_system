
from rest_framework.routers import DefaultRouter
from .views import (
    DepartmentViewSet, RoleViewSet, EmployeeViewSet,
    ProjectViewSet, AttendanceViewSet, LeaveRequestViewSet,
)

router = DefaultRouter()
router.register('departments', DepartmentViewSet)
router.register('roles', RoleViewSet)
router.register('employees', EmployeeViewSet)
router.register('projects', ProjectViewSet)
router.register('attendance', AttendanceViewSet)
router.register('leave-requests', LeaveRequestViewSet)

urlpatterns = router.urls