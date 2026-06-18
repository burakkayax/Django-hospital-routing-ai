# Hastane Hasta Yönlendirme Sistemi

Django ile Web Programlama II dönem sonu projesi için geliştirilmiş, modüler monolit yapıda çalışan AI destekli hasta yönlendirme uygulamasıdır.

## Amaç

Hasta, semptom açıklaması girerek başvuru oluşturur. Sistem bu metni yerel ve kural tabanlı bir analiz fonksiyonu ile değerlendirir; poliklinik önerisi, öncelik önerisi, kısa özet ve önerilen yanıt üretir. Yetkili hastane personeli bu çıktıyı nihai karar olarak değil, yardımcı bilgi olarak görür ve manuel değerlendirme yapar.

## Tıbbi Uyarı

Bu sistem tıbbi teşhis koymaz. AI çıktıları tanı değil, sadece poliklinik yönlendirme önerisidir. Acil durumlarda 112 veya en yakın acil servise başvurulmalıdır.

## Kurulum

```powershell
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py seed_demo_data
python manage.py runserver
```

Uygulama varsayılan olarak `http://127.0.0.1:8000/` adresinde çalışır.

## Test

```powershell
python manage.py test
```

## Test Kullanıcıları

Seed komutu aşağıdaki kullanıcıları oluşturur ve tekrar çalıştırıldığında parolalarını demo değerlerine sıfırlar:

| Rol | Kullanıcı adı | Şifre |
| --- | --- | --- |
| ADMIN | admin | Admin12345! |
| STAFF | staff | Staff12345! |
| PATIENT | patient | Patient12345! |

## Modüller

- `apps/accounts`: CustomUser modeli, rol bilgisi, kayıt, giriş, çıkış ve yetki yardımcıları.
- `apps/departments`: Poliklinik/departman modeli ve demo departman seed verisi.
- `apps/consultations`: Hasta başvuruları, yorumlar, durum geçmişi, değerlendirme formları ve başvuru servisleri.
- `apps/ai_assistant`: Kural tabanlı semptom analizi, çıktı doğrulama ve AIAnalysisLog modeli.
- `apps/reports`: STAFF ve ADMIN için dashboard istatistikleri.

## Model Özeti

- `CustomUser`: Django kullanıcısını `PATIENT`, `STAFF`, `ADMIN` rolleri ve personel departmanı ile genişletir.
- `Department`: Poliklinik adı, açıklaması ve aktiflik bilgisini tutar.
- `ConsultationRequest`: Hasta başvurusu, AI önerisi, manuel final karar alanları, durum ve atanan personel bilgisini tutar.
- `ConsultationComment`: Başvuruya eklenen yorumları tutar.
- `StatusHistory`: Durum değişikliklerini denetlenebilir şekilde kaydeder.
- `AIAnalysisLog`: Semptom girdisi, ham AI çıktısı, öneriler ve hata durumunu loglar.

## Ana Ekranlar

- `/`: Giriş durumuna göre hasta listesine veya dashboard'a yönlendirir.
- `/accounts/register/`: Hasta kaydı.
- `/accounts/login/`: Kullanıcı girişi.
- `/consultations/create/`: Hasta başvurusu oluşturma.
- `/consultations/my/`: Hastanın kendi başvuruları.
- `/consultations/staff/`: STAFF/ADMIN için erişilebilir başvurular.
- `/consultations/<id>/`: Başvuru detayı, AI önerisi, yorumlar ve durum geçmişi.
- `/consultations/<id>/review/`: STAFF/ADMIN manuel değerlendirme formu.
- `/reports/dashboard/`: STAFF/ADMIN rapor ekranı.

## AI Entegrasyonu Nasıl Çalışıyor?

Harici ücretli AI API kullanılmaz. `apps/ai_assistant/services.py` içindeki `analyze_symptoms` fonksiyonu semptom metnini küçük harfe indirger, Türkçe karakterleri normalize eder ve anahtar kelime kurallarıyla eşleştirir. Fonksiyon şu alanları döndürür:

```python
{
    "summary": "...",
    "suggested_department": "...",
    "suggested_priority": "low|medium|high|urgent",
    "suggested_reply": "...",
    "confidence": 0.0,
    "safety_notice": "..."
}
```

Çıktı `validators.py` içinde doğrulanır. Başvuru oluşturulurken önerilen departman ve öncelik `ConsultationRequest` üzerine kaydedilir; aynı çıktı ayrıca `AIAnalysisLog` tablosuna yazılır. Hata durumunda güvenli fallback olarak Dahiliye, medium öncelik ve düşük confidence kullanılır.

## AI Çıktısı Neden Nihai Karar Değil?

Kural tabanlı analiz sadece metin içindeki belirli anahtar kelimeleri yakalar. Hastanın yaşı, geçmiş hastalıkları, muayene bulguları, laboratuvar sonucu ve hekim değerlendirmesi sistemde yoktur. Bu nedenle AI çıktısı sadece personelin işini kolaylaştıran bir yönlendirme önerisidir. Nihai poliklinik, öncelik ve durum `final_department`, `final_priority` ve `status` alanlarıyla yetkili personel tarafından manuel belirlenir.

## Yetki Sistemi

- `PATIENT`: Sadece kendi başvurularını görebilir ve yeni başvuru oluşturabilir.
- `STAFF`: Kendisine atanmış veya kendi departmanı ile ilişkili başvuruları görebilir ve değerlendirebilir.
- `ADMIN`: Tüm başvuruları görebilir, değerlendirebilir ve dashboard'a erişebilir.

Ortak yetki kontrolleri `apps/accounts/permissions.py` içinde tutulur. Hasta, form üzerinden final karar alanlarını değiştiremez. `resolved` veya `cancelled` durumundaki başvurular form ve servis katmanında tekrar güncellenemez.

## Bilinen Eksikler

- Gerçek hastane entegrasyonu, randevu sistemi ve SMS/e-posta bildirimi yoktur.
- AI analizi makine öğrenmesi modeli değildir; sadece açıklanabilir anahtar kelime kuralları kullanır.
- STAFF departman yetkisi tek departman üzerinden modellenmiştir.
- Üretim ortamı için güvenlik, logging ve deployment ayarları sade tutulmuştur.

## Geliştirme Önerileri

- Çoklu departman yetkisi eklenebilir.
- Başvuru filtreleme ve arama ekranları genişletilebilir.
- Bildirim sistemi ve randevu entegrasyonu eklenebilir.
- Kural seti test verileriyle zenginleştirilebilir.
- Dashboard için tarih aralığı filtresi eklenebilir.

## Sözlü Savunmada Açıklanacak Önemli Dosyalar

- `apps/ai_assistant/services.py`: Yerel AI analiz mantığı.
- `apps/ai_assistant/validators.py`: AI çıktısının doğrulanması ve fallback.
- `apps/consultations/services.py`: Başvuru oluşturma, AI loglama ve manuel değerlendirme akışı.
- `apps/accounts/permissions.py`: Rol bazlı erişim kontrolleri.
- `apps/reports/services.py`: Dashboard istatistikleri ve AI-manuel uyum oranları.
- `apps/departments/management/commands/seed_demo_data.py`: Demo verisi ve test kullanıcıları.
