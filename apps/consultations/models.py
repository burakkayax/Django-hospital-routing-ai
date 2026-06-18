from django.conf import settings
from django.db import models


class ConsultationRequest(models.Model):
    """Hasta başvurusu ve AI tarafından üretilen yönlendirme önerisini tutar."""

    class Priority(models.TextChoices):
        LOW = 'low', 'Düşük'
        MEDIUM = 'medium', 'Orta'
        HIGH = 'high', 'Yüksek'
        URGENT = 'urgent', 'Acil'

    class Status(models.TextChoices):
        NEW = 'new', 'Yeni'
        UNDER_REVIEW = 'under_review', 'İncelemede'
        REDIRECTED = 'redirected', 'Yönlendirildi'
        RESOLVED = 'resolved', 'Çözüldü'
        CANCELLED = 'cancelled', 'İptal Edildi'

    patient = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='consultation_requests',
    )
    title = models.CharField(max_length=180)
    symptoms_text = models.TextField()
    suggested_department = models.ForeignKey(
        'departments.Department',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='suggested_consultations',
    )
    final_department = models.ForeignKey(
        'departments.Department',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='final_consultations',
    )
    suggested_priority = models.CharField(
        max_length=20,
        choices=Priority.choices,
        default=Priority.MEDIUM,
    )
    final_priority = models.CharField(
        max_length=20,
        choices=Priority.choices,
        blank=True,
    )
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.NEW)
    assigned_staff = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='assigned_consultations',
    )
    ai_summary = models.TextField(blank=True)
    ai_suggested_reply = models.TextField(blank=True)
    ai_confidence = models.FloatField(default=0.0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    @property
    def is_terminal(self):
        return self.status in {self.Status.RESOLVED, self.Status.CANCELLED}

    @property
    def effective_department(self):
        return self.final_department or self.suggested_department

    @property
    def effective_priority(self):
        return self.final_priority or self.suggested_priority

    def __str__(self):
        return f'#{self.pk} - {self.title}'


class ConsultationComment(models.Model):
    """Başvuru detayında hasta, personel veya yönetici tarafından eklenen not."""

    request = models.ForeignKey(
        ConsultationRequest,
        on_delete=models.CASCADE,
        related_name='comments',
    )
    author = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    text = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['created_at']

    def __str__(self):
        return f'{self.author} - {self.request_id}'


class StatusHistory(models.Model):
    """Başvurunun durum değişikliklerini denetlenebilir şekilde kaydeder."""

    request = models.ForeignKey(
        ConsultationRequest,
        on_delete=models.CASCADE,
        related_name='status_history',
    )
    old_status = models.CharField(max_length=20, choices=ConsultationRequest.Status.choices)
    new_status = models.CharField(max_length=20, choices=ConsultationRequest.Status.choices)
    changed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
    )
    note = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.request_id}: {self.old_status} -> {self.new_status}'

