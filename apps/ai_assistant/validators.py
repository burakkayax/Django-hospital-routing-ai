from .prompts import FALLBACK_OUTPUT, SAFETY_NOTICE

VALID_PRIORITIES = {'low', 'medium', 'high', 'urgent'}
KNOWN_DEPARTMENTS = {
    'Acil Servis',
    'Dahiliye',
    'Kardiyoloji',
    'Nöroloji',
    'Ortopedi',
    'Kulak Burun Boğaz',
    'Göz Hastalıkları',
    'Dermatoloji',
    'Psikiyatri',
    'Genel Cerrahi',
}


def normalize_ai_output(output):
    """AI çıktısını beklenen alanlara ve güvenli değerlere indirger."""
    if not isinstance(output, dict):
        return FALLBACK_OUTPUT.copy()

    cleaned = FALLBACK_OUTPUT.copy()
    cleaned.update({key: value for key, value in output.items() if value is not None})

    if cleaned['suggested_department'] not in KNOWN_DEPARTMENTS:
        cleaned['suggested_department'] = FALLBACK_OUTPUT['suggested_department']

    if cleaned['suggested_priority'] not in VALID_PRIORITIES:
        cleaned['suggested_priority'] = FALLBACK_OUTPUT['suggested_priority']

    try:
        confidence = float(cleaned['confidence'])
    except (TypeError, ValueError):
        confidence = FALLBACK_OUTPUT['confidence']
    cleaned['confidence'] = max(0.0, min(1.0, confidence))

    for key in ('summary', 'suggested_department', 'suggested_priority', 'suggested_reply', 'safety_notice'):
        cleaned[key] = str(cleaned.get(key, '')).strip() or FALLBACK_OUTPUT[key]

    cleaned['safety_notice'] = SAFETY_NOTICE
    return cleaned
