from django.db.models import F, Q

from apps.consultations.models import ConsultationRequest
from apps.consultations.services import get_visible_consultations_for_user


def _percent(part, whole):
    if not whole:
        return 0
    return round((part / whole) * 100, 1)


def _department_counts(queryset):
    counts = {}
    for consultation in queryset.select_related('final_department', 'suggested_department'):
        department = consultation.final_department or consultation.suggested_department
        name = department.name if department else 'Belirlenmedi'
        counts[name] = counts.get(name, 0) + 1
    return [{'name': name, 'count': count} for name, count in sorted(counts.items())]


def dashboard_stats(user):
    """Yetkili kullanıcının görebildiği başvurular üzerinden rapor metrikleri üretir."""
    queryset = get_visible_consultations_for_user(user)
    total_count = queryset.count()

    department_reviewed = queryset.filter(
        final_department__isnull=False,
        suggested_department__isnull=False,
    )
    department_match_count = department_reviewed.filter(
        final_department_id=F('suggested_department_id')
    ).count()

    priority_reviewed = queryset.exclude(final_priority='')
    priority_match_count = priority_reviewed.filter(final_priority=F('suggested_priority')).count()

    status_counts = []
    for value, label in ConsultationRequest.Status.choices:
        status_counts.append({'name': label, 'count': queryset.filter(status=value).count()})

    high_priority_filter = Q(final_priority__in=['high', 'urgent']) | Q(
        final_priority='',
        suggested_priority__in=['high', 'urgent'],
    )

    return {
        'total_count': total_count,
        'new_count': queryset.filter(status=ConsultationRequest.Status.NEW).count(),
        'under_review_count': queryset.filter(
            status=ConsultationRequest.Status.UNDER_REVIEW
        ).count(),
        'resolved_count': queryset.filter(status=ConsultationRequest.Status.RESOLVED).count(),
        'high_or_urgent_count': queryset.filter(high_priority_filter).count(),
        'department_counts': _department_counts(queryset),
        'status_counts': status_counts,
        'department_match_rate': _percent(department_match_count, department_reviewed.count()),
        'priority_match_rate': _percent(priority_match_count, priority_reviewed.count()),
    }
