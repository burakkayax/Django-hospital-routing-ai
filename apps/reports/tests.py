from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from apps.departments.models import Department


class DashboardPermissionTests(TestCase):
    def setUp(self):
        user_model = get_user_model()
        self.department = Department.objects.create(name='Dahiliye')
        self.staff = user_model.objects.create_user(
            username='staff_dashboard',
            password='Staff12345!',
            role=user_model.Role.STAFF,
            department=self.department,
        )
        self.patient = user_model.objects.create_user(
            username='patient_dashboard',
            password='Patient12345!',
            role=user_model.Role.PATIENT,
        )

    def test_staff_can_view_dashboard(self):
        self.client.force_login(self.staff)
        response = self.client.get(reverse('reports:dashboard'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Dashboard')

    def test_patient_cannot_view_dashboard(self):
        self.client.force_login(self.patient)
        response = self.client.get(reverse('reports:dashboard'))
        self.assertEqual(response.status_code, 403)

