from django.urls import path

from .views import (
    ConsultationCreateView,
    MyConsultationListView,
    StaffConsultationListView,
    consultation_detail,
    consultation_review,
)

app_name = 'consultations'

urlpatterns = [
    path('create/', ConsultationCreateView.as_view(), name='create'),
    path('my/', MyConsultationListView.as_view(), name='my'),
    path('staff/', StaffConsultationListView.as_view(), name='staff_list'),
    path('<int:pk>/', consultation_detail, name='detail'),
    path('<int:pk>/review/', consultation_review, name='review'),
]
