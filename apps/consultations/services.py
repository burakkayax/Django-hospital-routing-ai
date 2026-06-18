from django.core.exceptions import ValidationError
from django.db import transaction
from django.db.models import Q

from apps.accounts.permissions import is_admin, is_patient, is_staff_member
from apps.ai_assistant.models import AIAnalysisLog
from apps.ai_assistant.prompts import FALLBACK_OUTPUT
from apps.ai_assistant.services import analyze_symptoms
from apps.ai_assistant.validators import normalize_ai_output
from apps.departments.models import Department

from .models import ConsultationRequest, StatusHistory


def get_visible_consultations_for_user(user):
    """Kullanıcının rolüne göre görebileceği başvuru queryset'ini döndürür."""
    queryset = ConsultationRequest.objects.select_related(
        'patient',
        'suggested_department',
        'final_department',
        'assigned_staff',
    )

    if is_admin(user):
        return queryset
    if is_patient(user):
        return queryset.filter(patient=user)
    if is_staff_member(user):
        staff_filter = Q(assigned_staff=user)
        if user.department_id:
            staff_filter |= Q(suggested_department_id=user.department_id) | Q(
                final_department_id=user.department_id
            )
        return queryset.filter(staff_filter).distinct()
    return queryset.none()


def _get_department_by_ai_name(name):
    department, _ = Department.objects.get_or_create(
        name=name,
        defaults={'description': 'AI yönlendirme önerisi için otomatik oluşturuldu.'},
    )
    return department


@transaction.atomic
def create_consultation_request(patient, title, symptoms_text):
    """Başvuruyu oluşturur, AI analizini çalıştırır ve analiz logunu kaydeder."""
    success = True
    error_message = ''
    try:
        ai_output = normalize_ai_output(analyze_symptoms(symptoms_text))
    except Exception as exc:
        ai_output = normalize_ai_output(FALLBACK_OUTPUT)
        success = False
        error_message = str(exc)

    suggested_department = _get_department_by_ai_name(ai_output['suggested_department'])
    consultation = ConsultationRequest.objects.create(
        patient=patient,
        title=title,
        symptoms_text=symptoms_text,
        suggested_department=suggested_department,
        suggested_priority=ai_output['suggested_priority'],
        ai_summary=ai_output['summary'],
        ai_suggested_reply=ai_output['suggested_reply'],
        ai_confidence=ai_output['confidence'],
    )

    AIAnalysisLog.objects.create(
        request=consultation,
        input_text=symptoms_text,
        raw_output=ai_output,
        summary=ai_output['summary'],
        suggested_department_name=ai_output['suggested_department'],
        suggested_priority=ai_output['suggested_priority'],
        suggested_reply=ai_output['suggested_reply'],
        confidence=ai_output['confidence'],
        success=success,
        error_message=error_message,
    )
    return consultation


@transaction.atomic
def update_consultation_review(consultation, reviewer, cleaned_data):
    """Yetkili personel değerlendirmesini uygular ve durum değişimini loglar."""
    if consultation.is_terminal:
        raise ValidationError('Çözülen veya iptal edilen başvurular tekrar güncellenemez.')

    old_status = consultation.status
    consultation.final_department = cleaned_data.get('final_department')
    consultation.final_priority = cleaned_data.get('final_priority') or ''
    consultation.status = cleaned_data.get('status')
    consultation.assigned_staff = cleaned_data.get('assigned_staff')
    consultation.save()

    if old_status != consultation.status:
        StatusHistory.objects.create(
            request=consultation,
            old_status=old_status,
            new_status=consultation.status,
            changed_by=reviewer,
            note=cleaned_data.get('note', ''),
        )
    return consultation
