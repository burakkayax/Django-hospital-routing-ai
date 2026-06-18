# Ekran Dokümantasyonu

Bu proje klasik Django template tabanlıdır; JSON API yerine web ekranları üzerinden çalışır.

| URL | Ekran | Amaç | Erişen Roller |
| --- | --- | --- | --- |
| `/` | Ana yönlendirme | Giriş yapan kullanıcıyı rolüne göre hasta listesine veya dashboard'a yönlendirir. | Herkes |
| `/accounts/register/` | Hasta kaydı | Yeni kullanıcıyı varsayılan `PATIENT` rolüyle kaydeder. | Giriş yapmamış kullanıcı |
| `/accounts/login/` | Giriş | Kullanıcı oturumu açar. | Herkes |
| `/accounts/logout/` | Çıkış | Kullanıcı oturumunu kapatır. | Giriş yapan kullanıcı |
| `/consultations/create/` | Başvuru oluşturma | Hasta semptom metni girer; sistem AI yönlendirme önerisi üretir. | PATIENT |
| `/consultations/my/` | Başvurularım | Hastanın kendi başvurularını listeler. | PATIENT |
| `/consultations/staff/` | Personel başvuru listesi | Staff için atanmış/departman ilişkili, admin için tüm başvuruları listeler. | STAFF, ADMIN |
| `/consultations/<id>/` | Başvuru detayı | Semptom metni, AI önerisi, manuel değerlendirme, yorum ve durum geçmişini gösterir. | Başvuru sahibi PATIENT, ilgili STAFF, ADMIN |
| `/consultations/<id>/review/` | Başvuru değerlendirme | Final departman, final öncelik, durum ve atanan personeli günceller. | İlgili STAFF, ADMIN |
| `/reports/dashboard/` | Rapor dashboard | Başvuru sayıları, departman/durum dağılımları ve AI-manuel uyum oranlarını gösterir. | STAFF, ADMIN |
| `/admin/` | Django admin | Modelleri yönetmek için Django admin paneli. | Admin panel yetkili kullanıcıları |

## Başvuru Detayında Görünen AI Alanları

- AI özeti
- Önerilen poliklinik
- Önerilen öncelik
- Önerilen yanıt
- Confidence değeri
- Tıbbi teşhis olmadığı uyarısı

## Yetki Notları

- Hasta başka bir hastanın başvuru detayına erişirse 403 döner.
- Staff sadece kendisine atanmış veya kendi departmanıyla ilişkili başvuruları görebilir.
- Admin tüm başvuruları görebilir.
- `resolved` veya `cancelled` durumundaki başvurular değerlendirme ekranından güncellenemez.
