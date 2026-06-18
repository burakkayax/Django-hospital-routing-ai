SAFETY_NOTICE = (
    'Bu öneri tıbbi teşhis değildir. Acil durumlarda 112 veya en yakın acil servise '
    'başvurulmalıdır.'
)

FALLBACK_OUTPUT = {
    'summary': 'Semptom metni otomatik olarak özetlenemedi.',
    'suggested_department': 'Dahiliye',
    'suggested_priority': 'medium',
    'suggested_reply': (
        'Şikayetiniz bir sağlık personeli tarafından değerlendirilmelidir. '
        'Acil veya hızla kötüleşen bir durum varsa 112 veya en yakın acil servise başvurun.'
    ),
    'confidence': 0.3,
    'safety_notice': SAFETY_NOTICE,
}

DEPARTMENT_RULES = [
    {
        'department': 'Acil Servis',
        'priority': 'urgent',
        'keywords': [
            'göğüs ağrısı',
            'gogus agrisi',
            'nefes darlığı',
            'nefes alamıyorum',
            'bayılma',
            'bilinç kaybı',
            'şiddetli kanama',
            'kanama durmuyor',
            'felç',
        ],
        'reply': 'Belirtiler acil değerlendirme gerektirebilir. 112 veya en yakın acil servise başvurun.',
    },
    {
        'department': 'Kardiyoloji',
        'priority': 'high',
        'keywords': ['kalp çarpıntısı', 'çarpıntı', 'tansiyon', 'göğüs baskısı', 'kalp ağrısı'],
        'reply': 'Kalp ve dolaşım sistemi ile ilgili değerlendirme için Kardiyoloji uygun olabilir.',
    },
    {
        'department': 'Nöroloji',
        'priority': 'high',
        'keywords': ['baş ağrısı', 'uyuşma', 'baş dönmesi', 'nöbet', 'denge kaybı', 'migren'],
        'reply': 'Sinir sistemi ile ilişkili belirtiler için Nöroloji değerlendirmesi önerilebilir.',
    },
    {
        'department': 'Ortopedi',
        'priority': 'medium',
        'keywords': ['kırık', 'burkulma', 'eklem ağrısı', 'bel ağrısı', 'diz ağrısı', 'incinme'],
        'reply': 'Kemik, eklem veya kas sistemi şikayetleri için Ortopedi uygun olabilir.',
    },
    {
        'department': 'Kulak Burun Boğaz',
        'priority': 'medium',
        'keywords': ['boğaz ağrısı', 'kulak ağrısı', 'burun tıkanıklığı', 'sinüzit', 'işitme'],
        'reply': 'Kulak, burun veya boğazla ilgili şikayetler için KBB değerlendirmesi önerilebilir.',
    },
    {
        'department': 'Göz Hastalıkları',
        'priority': 'medium',
        'keywords': ['görme bulanıklığı', 'göz kızarıklığı', 'göz ağrısı', 'çift görme', 'göz sulanması'],
        'reply': 'Gözle ilgili belirtiler için Göz Hastalıkları polikliniği uygun olabilir.',
    },
    {
        'department': 'Dermatoloji',
        'priority': 'low',
        'keywords': ['döküntü', 'kaşıntı', 'cilt lekesi', 'sivilce', 'egzama', 'kızarıklık'],
        'reply': 'Ciltle ilgili şikayetler için Dermatoloji değerlendirmesi önerilebilir.',
    },
    {
        'department': 'Psikiyatri',
        'priority': 'medium',
        'keywords': ['yoğun kaygı', 'panik', 'uykusuzluk', 'depresif', 'anksiyete', 'stres'],
        'reply': 'Ruh sağlığı ve uyku ile ilgili belirtiler için Psikiyatri değerlendirmesi önerilebilir.',
    },
    {
        'department': 'Genel Cerrahi',
        'priority': 'high',
        'keywords': ['şiddetli karın ağrısı', 'apandisit', 'karında sertlik', 'fıtık', 'safra'],
        'reply': 'Cerrahi değerlendirme gerektirebilecek karın bölgesi şikayetleri için Genel Cerrahi uygun olabilir.',
    },
    {
        'department': 'Dahiliye',
        'priority': 'medium',
        'keywords': ['mide bulantısı', 'karın ağrısı', 'halsizlik', 'ateş', 'öksürük', 'ishal', 'kusma'],
        'reply': 'Genel dahili şikayetler için Dahiliye değerlendirmesi önerilebilir.',
    },
]
