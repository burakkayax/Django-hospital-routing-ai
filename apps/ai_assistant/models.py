from django.db import models


class AIAnalysisLog(models.Model):
    """Yerel kural tabanlı analiz çıktısını başvuru ile birlikte saklar."""

    request = models.ForeignKey(
        'consultations.ConsultationRequest',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='ai_logs',
    )
    input_text = models.TextField()
    raw_output = models.JSONField(default=dict, blank=True)
    summary = models.TextField(blank=True)
    suggested_department_name = models.CharField(max_length=120, blank=True)
    suggested_priority = models.CharField(max_length=20, blank=True)
    suggested_reply = models.TextField(blank=True)
    confidence = models.FloatField(default=0.0)
    success = models.BooleanField(default=True)
    error_message = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        status = 'başarılı' if self.success else 'hatalı'
        return f'AI analizi #{self.pk} ({status})'

