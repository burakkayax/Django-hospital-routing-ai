from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand

from apps.consultations.models import ConsultationRequest, StatusHistory
from apps.consultations.services import create_consultation_request
from apps.departments.models import Department


DEPARTMENTS = [
    ('Acil Servis', 'Acil müdahale gerektirebilecek başvurular.'),
    ('Dahiliye', 'Genel iç hastalıkları değerlendirmeleri.'),
    ('Kardiyoloji', 'Kalp ve dolaşım sistemi şikayetleri.'),
    ('Nöroloji', 'Sinir sistemi ile ilgili şikayetler.'),
    ('Ortopedi', 'Kemik, eklem ve kas sistemi şikayetleri.'),
    ('Kulak Burun Boğaz', 'Kulak, burun ve boğaz hastalıkları.'),
    ('Göz Hastalıkları', 'Göz ve görme ile ilgili şikayetler.'),
    ('Dermatoloji', 'Cilt hastalıkları ve deri bulguları.'),
    ('Psikiyatri', 'Ruh sağlığı ve uyku şikayetleri.'),
    ('Genel Cerrahi', 'Cerrahi değerlendirme gerektirebilecek durumlar.'),
]


class Command(BaseCommand):
    help = 'Demo departmanları, kullanıcıları ve örnek başvuruları oluşturur.'

    def handle(self, *args, **options):
        departments = {}
        for name, description in DEPARTMENTS:
            department, _ = Department.objects.get_or_create(
                name=name,
                defaults={'description': description, 'is_active': True},
            )
            departments[name] = department

        user_model = get_user_model()
        admin = self._upsert_user(
            user_model,
            username='admin',
            password='Admin12345!',
            role=user_model.Role.ADMIN,
            is_staff=True,
            is_superuser=True,
        )
        staff = self._upsert_user(
            user_model,
            username='staff',
            password='Staff12345!',
            role=user_model.Role.STAFF,
            is_staff=True,
            is_superuser=False,
            department=departments['Dahiliye'],
        )
        patient = self._upsert_user(
            user_model,
            username='patient',
            password='Patient12345!',
            role=user_model.Role.PATIENT,
            is_staff=False,
            is_superuser=False,
        )

        self._create_sample_if_missing(
            patient,
            'Göğüs ağrısı ve nefes darlığı',
            'Yaklaşık bir saattir göğüs ağrısı ve nefes darlığı yaşıyorum.',
        )
        review_sample = self._create_sample_if_missing(
            patient,
            'Ateş ve halsizlik',
            'İki gündür ateş, halsizlik ve mide bulantısı var.',
        )
        if review_sample.status == ConsultationRequest.Status.NEW:
            review_sample.assigned_staff = staff
            review_sample.final_department = departments['Dahiliye']
            review_sample.final_priority = ConsultationRequest.Priority.MEDIUM
            review_sample.status = ConsultationRequest.Status.UNDER_REVIEW
            review_sample.save()
            StatusHistory.objects.create(
                request=review_sample,
                old_status=ConsultationRequest.Status.NEW,
                new_status=ConsultationRequest.Status.UNDER_REVIEW,
                changed_by=staff,
                note='Demo veri için incelemeye alındı.',
            )

        resolved_sample = self._create_sample_if_missing(
            patient,
            'Diz burkulması',
            'Merdivenden inerken dizim burkuldu, eklem ağrısı ve şişlik var.',
        )
        if resolved_sample.status == ConsultationRequest.Status.NEW:
            resolved_sample.assigned_staff = staff
            resolved_sample.final_department = departments['Ortopedi']
            resolved_sample.final_priority = ConsultationRequest.Priority.MEDIUM
            resolved_sample.status = ConsultationRequest.Status.RESOLVED
            resolved_sample.save()
            StatusHistory.objects.create(
                request=resolved_sample,
                old_status=ConsultationRequest.Status.NEW,
                new_status=ConsultationRequest.Status.RESOLVED,
                changed_by=admin,
                note='Demo veri için çözüldü.',
            )

        self.stdout.write(self.style.SUCCESS('Demo veriler hazır.'))

    def _upsert_user(
        self,
        user_model,
        username,
        password,
        role,
        is_staff,
        is_superuser,
        department=None,
    ):
        user, _ = user_model.objects.get_or_create(username=username, defaults={'email': f'{username}@demo.local'})
        user.role = role
        user.is_staff = is_staff
        user.is_superuser = is_superuser
        user.department = department
        user.set_password(password)
        user.save()
        return user

    def _create_sample_if_missing(self, patient, title, symptoms_text):
        existing = ConsultationRequest.objects.filter(patient=patient, title=title).first()
        if existing:
            return existing
        return create_consultation_request(patient, title, symptoms_text)
