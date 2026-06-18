from django.contrib.auth.models import AbstractUser
from django.db import models


class CustomUser(AbstractUser):
    """Django kullanıcısını hastane rolü ve personel departmanı ile genişletir."""

    class Role(models.TextChoices):
        PATIENT = 'PATIENT', 'Hasta'
        STAFF = 'STAFF', 'Personel'
        ADMIN = 'ADMIN', 'Yönetici'

    role = models.CharField(max_length=20, choices=Role.choices, default=Role.PATIENT)
    department = models.ForeignKey(
        'departments.Department',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='staff_members',
        help_text='Sadece hastane personeli için yetkili olduğu departman.',
    )

    @property
    def is_patient_role(self):
        return self.role == self.Role.PATIENT

    @property
    def is_staff_role(self):
        return self.role == self.Role.STAFF

    @property
    def is_admin_role(self):
        return self.role == self.Role.ADMIN

    def save(self, *args, **kwargs):
        if self.is_superuser:
            self.role = self.Role.ADMIN
        super().save(*args, **kwargs)

