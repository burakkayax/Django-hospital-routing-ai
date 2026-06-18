from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from apps.ai_assistant.models import AIAnalysisLog
from apps.departments.models import Department

from .models import ConsultationRequest
from .services import create_consultation_request


class ConsultationFlowTests(TestCase):
    def setUp(self):
        self.user_model = get_user_model()
        self.dahiliye = Department.objects.create(name='Dahiliye', description='Genel değerlendirme')
        self.ortopedi = Department.objects.create(name='Ortopedi', description='Kas iskelet sistemi')
        self.patient = self.user_model.objects.create_user(
            username='patient1',
            password='Patient12345!',
            role=self.user_model.Role.PATIENT,
        )
        self.other_patient = self.user_model.objects.create_user(
            username='patient2',
            password='Patient12345!',
            role=self.user_model.Role.PATIENT,
        )
        self.staff = self.user_model.objects.create_user(
            username='staff1',
            password='Staff12345!',
            role=self.user_model.Role.STAFF,
            department=self.dahiliye,
            is_staff=True,
        )
        self.admin = self.user_model.objects.create_user(
            username='admin1',
            password='Admin12345!',
            role=self.user_model.Role.ADMIN,
            is_staff=True,
            is_superuser=True,
        )
        self.consultation = create_consultation_request(
            self.patient,
            'Ateş ve halsizlik',
            'İki gündür ateş, halsizlik ve mide bulantısı şikayetim var.',
        )
        self.other_consultation = create_consultation_request(
            self.other_patient,
            'Bel ağrısı',
            'Bel ağrısı ve eklem ağrısı nedeniyle başvuru yapmak istiyorum.',
        )

    def test_patient_can_view_own_consultation(self):
        self.client.force_login(self.patient)
        response = self.client.get(reverse('consultations:detail', args=[self.consultation.pk]))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Ateş ve halsizlik')

    def test_patient_cannot_view_another_patients_consultation(self):
        self.client.force_login(self.patient)
        response = self.client.get(reverse('consultations:detail', args=[self.other_consultation.pk]))
        self.assertEqual(response.status_code, 403)

    def test_ai_analysis_log_is_created_with_consultation(self):
        self.assertTrue(AIAnalysisLog.objects.filter(request=self.consultation).exists())
        self.assertEqual(self.consultation.suggested_department.name, 'Dahiliye')
        self.assertGreater(self.consultation.ai_confidence, 0)

    def test_resolved_consultation_cannot_be_updated(self):
        self.consultation.status = ConsultationRequest.Status.RESOLVED
        self.consultation.save()

        self.client.force_login(self.admin)
        response = self.client.post(
            reverse('consultations:review', args=[self.consultation.pk]),
            {
                'final_department': self.ortopedi.pk,
                'final_priority': ConsultationRequest.Priority.HIGH,
                'status': ConsultationRequest.Status.REDIRECTED,
                'assigned_staff': self.staff.pk,
                'note': 'Bu güncelleme uygulanmamalı.',
            },
        )

        self.consultation.refresh_from_db()
        self.assertEqual(response.status_code, 200)
        self.assertEqual(self.consultation.status, ConsultationRequest.Status.RESOLVED)
        self.assertIsNone(self.consultation.final_department)

