import django.test
from django.apps import apps
from django.contrib.auth.models import Group, Permission
from django.db.models.signals import post_migrate

from padam_django.apps.shifts.admin import (
    BusShiftAdmin,
    BusStopAdmin,
    ShiftAdminSite,
    shift_admin,
)
from padam_django.apps.shifts.apps import ShiftsConfig
from padam_django.apps.shifts.models import BusShift, BusStop
from padam_django.apps.users.factories import UserFactory


class MockRequest:
    pass


class BusShiftPermissionSignalTest(django.test.TestCase):
    def test_creation_signal_sent(self) -> None:
        Group.objects.filter(name="Shift managers").delete()

        post_migrate.send(sender=apps.get_app_config("shifts"), app_config=ShiftsConfig)

        group = Group.objects.get(name="Shift managers")
        self.assertTrue(group.permissions.filter(codename="can_manage_shifts").exists())


class BusShiftPermissionTest(django.test.TestCase):
    def setUp(self):
        self.permission = Permission.objects.get(codename="can_manage_shifts")
        self.non_manager_user = UserFactory()
        self.manager_user = UserFactory()
        self.group = Group.objects.get(name="Shift managers")
        self.manager_user.groups.add(self.group)
        self.bus_shift_admin = BusShiftAdmin(
            model=BusShift, admin_site=ShiftAdminSite()
        )
        self.bus_stop_admin = BusStopAdmin(model=BusStop, admin_site=ShiftAdminSite())

    def test_user_in_shift_managers_group_has_permission(self) -> None:
        self.assertTrue(self.manager_user.has_perm("shifts.can_manage_shifts"))

    def test_user_not_in_shift_managers_group_does_not_have_access(self) -> None:
        self.assertFalse(self.non_manager_user.has_perm("shifts.can_manage_shifts"))

    def test_manager_can_add_and_change_bus_shifts(self) -> None:
        mock_request = MockRequest()
        mock_request.user = self.manager_user
        self.assertTrue(self.bus_shift_admin.has_add_permission(mock_request))
        self.assertTrue(self.bus_shift_admin.has_change_permission(mock_request))
        self.assertFalse(self.bus_shift_admin.has_delete_permission(mock_request))

    def test_non_manager_cannot_add_or_change_bus_shifts(self) -> None:
        mock_request = MockRequest()
        mock_request.user = self.non_manager_user
        self.assertFalse(self.bus_shift_admin.has_add_permission(mock_request))
        self.assertFalse(self.bus_shift_admin.has_change_permission(mock_request))
        self.assertFalse(self.bus_shift_admin.has_delete_permission(mock_request))

    def test_superuser_can_add_and_change_bus_shifts(self) -> None:
        mock_request = MockRequest()
        mock_request.user = UserFactory(is_superuser=True)
        self.assertTrue(self.bus_shift_admin.has_add_permission(mock_request))
        self.assertTrue(self.bus_shift_admin.has_change_permission(mock_request))

    def test_manager_can_access_admin_site(self) -> None:
        mock_request = MockRequest()
        mock_request.user = self.manager_user
        self.assertTrue(shift_admin.has_permission(mock_request))

    def test_non_manager_cannot_access_admin_site(self) -> None:
        mock_request = MockRequest()
        mock_request.user = self.non_manager_user
        self.assertFalse(shift_admin.has_permission(mock_request))

    def test_superuser_can_access_admin_site(self) -> None:
        mock_request = MockRequest()
        mock_request.user = UserFactory(is_superuser=True)
        self.assertTrue(shift_admin.has_permission(mock_request))
