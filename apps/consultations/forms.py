from django import forms
from django.contrib.auth import get_user_model

from apps.departments.models import Department

from .models import ConsultationComment, ConsultationRequest


class ConsultationCreateForm(forms.ModelForm):
    class Meta:
        model = ConsultationRequest
        fields = ('title', 'symptoms_text')
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control'}),
            'symptoms_text': forms.Textarea(attrs={'class': 'form-control', 'rows': 7}),
        }

    def clean_symptoms_text(self):
        text = self.cleaned_data['symptoms_text'].strip()
        if len(text) < 10:
            raise forms.ValidationError('Lütfen semptom açıklamasını biraz daha detaylandırın.')
        return text


class ConsultationReviewForm(forms.ModelForm):
    note = forms.CharField(
        label='Durum notu',
        required=False,
        widget=forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
    )

    class Meta:
        model = ConsultationRequest
        fields = ('final_department', 'final_priority', 'status', 'assigned_staff')
        widgets = {
            'final_department': forms.Select(attrs={'class': 'form-control'}),
            'final_priority': forms.Select(attrs={'class': 'form-control'}),
            'status': forms.Select(attrs={'class': 'form-control'}),
            'assigned_staff': forms.Select(attrs={'class': 'form-control'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        user_model = get_user_model()
        self.fields['final_department'].queryset = Department.objects.filter(is_active=True)
        self.fields['final_department'].required = False
        self.fields['final_priority'].required = False
        self.fields['assigned_staff'].queryset = user_model.objects.filter(
            role=user_model.Role.STAFF
        ).order_by('username')
        self.fields['assigned_staff'].required = False

    def clean(self):
        cleaned_data = super().clean()
        if self.instance and self.instance.pk and self.instance.is_terminal:
            raise forms.ValidationError('Çözülen veya iptal edilen başvurular tekrar güncellenemez.')
        return cleaned_data


class ConsultationCommentForm(forms.ModelForm):
    class Meta:
        model = ConsultationComment
        fields = ('text',)
        widgets = {
            'text': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }
        labels = {'text': 'Yorum'}
