import unicodedata

from .prompts import DEPARTMENT_RULES, FALLBACK_OUTPUT, SAFETY_NOTICE
from .validators import normalize_ai_output


def _normalize_text(text):
    text = (text or '').casefold().replace('ı', 'i')
    normalized = unicodedata.normalize('NFKD', text)
    return normalized.encode('ascii', 'ignore').decode('ascii')


def _matched_keywords(text, keywords):
    haystack = _normalize_text(text)
    return [keyword for keyword in keywords if _normalize_text(keyword) in haystack]


def _make_summary(text):
    compact = ' '.join((text or '').split())
    if not compact:
        return FALLBACK_OUTPUT['summary']
    if len(compact) <= 180:
        return f'Hasta şu şikayetleri bildirdi: {compact}'
    return f'Hasta şu şikayetleri bildirdi: {compact[:177]}...'


def _confidence_for_match(match_count, urgent=False):
    base = 0.72 if urgent else 0.55
    return min(0.95, base + (match_count * 0.08))


def analyze_symptoms(symptoms_text: str) -> dict:
    """
    Semptom metnini yerel anahtar kelime kurallarıyla analiz eder.

    Bu fonksiyon tanı koymaz; sadece poliklinik, öncelik ve hasta yanıtı önerisi üretir.
    """
    try:
        text = (symptoms_text or '').strip()
        if not text:
            return normalize_ai_output(FALLBACK_OUTPUT)

        for rule in DEPARTMENT_RULES:
            matches = _matched_keywords(text, rule['keywords'])
            if matches:
                output = {
                    'summary': _make_summary(text),
                    'suggested_department': rule['department'],
                    'suggested_priority': rule['priority'],
                    'suggested_reply': rule['reply'],
                    'confidence': _confidence_for_match(
                        len(matches),
                        urgent=rule['priority'] == 'urgent',
                    ),
                    'safety_notice': SAFETY_NOTICE,
                }
                return normalize_ai_output(output)

        default_output = {
            'summary': _make_summary(text),
            'suggested_department': 'Dahiliye',
            'suggested_priority': 'low',
            'suggested_reply': (
                'Belirtiler net bir polikliniğe eşleşmedi. İlk değerlendirme için Dahiliye uygun olabilir.'
            ),
            'confidence': 0.42,
            'safety_notice': SAFETY_NOTICE,
        }
        return normalize_ai_output(default_output)
    except Exception:
        return normalize_ai_output(FALLBACK_OUTPUT)
