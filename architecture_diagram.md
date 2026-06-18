# Mimari Diyagram

```text
project_root
|
+-- config
|   +-- settings.py
|   +-- urls.py
|   +-- wsgi.py / asgi.py
|
+-- apps
|   |
|   +-- accounts
|   |   +-- CustomUser
|   |   +-- Register/Login views
|   |   +-- permissions.py
|   |
|   +-- departments
|   |   +-- Department
|   |   +-- seed_demo_data command
|   |
|   +-- consultations
|   |   +-- ConsultationRequest
|   |   +-- ConsultationComment
|   |   +-- StatusHistory
|   |   +-- forms.py
|   |   +-- services.py
|   |
|   +-- ai_assistant
|   |   +-- analyze_symptoms()
|   |   +-- normalize_ai_output()
|   |   +-- AIAnalysisLog
|   |
|   +-- reports
|       +-- dashboard_stats()
|       +-- DashboardView
|
+-- templates
+-- static/css
```

## Modül İlişkileri

```text
accounts.CustomUser
    |
    | patient / assigned_staff / changed_by / author
    v
consultations.ConsultationRequest
    |                         |
    | suggested/final dept    | AI log
    v                         v
departments.Department     ai_assistant.AIAnalysisLog
    ^
    |
reports.dashboard_stats()
    |
    +-- consultations verileri üzerinden rapor üretir
```

## Akış

```text
PATIENT
  |
  v
Başvuru oluşturma formu
  |
  v
consultations.services.create_consultation_request()
  |
  +-- ai_assistant.services.analyze_symptoms()
  |       |
  |       +-- kural tabanlı poliklinik/öncelik önerisi
  |
  +-- ConsultationRequest kaydı
  +-- AIAnalysisLog kaydı
  |
  v
STAFF / ADMIN manuel değerlendirme
  |
  +-- final_department
  +-- final_priority
  +-- status
  +-- assigned_staff
  |
  v
StatusHistory ve dashboard raporları
```
