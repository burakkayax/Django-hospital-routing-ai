from .models import CustomUser


def is_patient(user):
    return user.is_authenticated and user.role == CustomUser.Role.PATIENT


def is_staff_member(user):
    return user.is_authenticated and user.role == CustomUser.Role.STAFF


def is_admin(user):
    return user.is_authenticated and user.role == CustomUser.Role.ADMIN


def can_access_staff_area(user):
    return is_staff_member(user) or is_admin(user)


def can_view_consultation(user, consultation):
    """Rol ve departman ilişkisine göre başvuru detayına erişimi kontrol eder."""
    if not user.is_authenticated:
        return False
    if is_admin(user):
        return True
    if is_patient(user):
        return consultation.patient_id == user.id
    if is_staff_member(user):
        if consultation.assigned_staff_id == user.id:
            return True
        if user.department_id is None:
            return False
        return (
            consultation.final_department_id == user.department_id
            or consultation.suggested_department_id == user.department_id
        )
    return False


def can_review_consultation(user, consultation):
    return can_access_staff_area(user) and can_view_consultation(user, consultation)
