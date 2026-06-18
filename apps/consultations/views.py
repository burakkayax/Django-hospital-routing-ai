from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.core.exceptions import PermissionDenied, ValidationError
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.views.generic import CreateView, ListView

from apps.accounts.permissions import (
    can_access_staff_area,
    can_review_consultation,
    can_view_consultation,
    is_patient,
)

from .forms import ConsultationCommentForm, ConsultationCreateForm, ConsultationReviewForm
from .models import ConsultationRequest
from .services import create_consultation_request, get_visible_consultations_for_user, update_consultation_review


def home(request):
    if request.user.is_authenticated:
        if can_access_staff_area(request.user):
            return redirect('reports:dashboard')
        return redirect('consultations:my')
    return render(request, 'home.html')


class PatientRequiredMixin(UserPassesTestMixin):
    def test_func(self):
        return is_patient(self.request.user)


class StaffAreaRequiredMixin(UserPassesTestMixin):
    def test_func(self):
        return can_access_staff_area(self.request.user)


class ConsultationCreateView(LoginRequiredMixin, PatientRequiredMixin, CreateView):
    form_class = ConsultationCreateForm
    template_name = 'consultations/create.html'

    def form_valid(self, form):
        consultation = create_consultation_request(
            patient=self.request.user,
            title=form.cleaned_data['title'],
            symptoms_text=form.cleaned_data['symptoms_text'],
        )
        messages.success(self.request, 'Başvurunuz oluşturuldu ve yönlendirme önerisi üretildi.')
        return redirect('consultations:detail', pk=consultation.pk)


class MyConsultationListView(LoginRequiredMixin, PatientRequiredMixin, ListView):
    template_name = 'consultations/my_list.html'
    context_object_name = 'consultations'

    def get_queryset(self):
        return get_visible_consultations_for_user(self.request.user)


class StaffConsultationListView(LoginRequiredMixin, StaffAreaRequiredMixin, ListView):
    template_name = 'consultations/staff_list.html'
    context_object_name = 'consultations'

    def get_queryset(self):
        return get_visible_consultations_for_user(self.request.user)


@login_required
def consultation_detail(request, pk):
    consultation = get_object_or_404(
        ConsultationRequest.objects.select_related(
            'patient',
            'suggested_department',
            'final_department',
            'assigned_staff',
        ).prefetch_related('comments__author', 'status_history__changed_by'),
        pk=pk,
    )
    if not can_view_consultation(request.user, consultation):
        raise PermissionDenied

    if request.method == 'POST':
        comment_form = ConsultationCommentForm(request.POST)
        if comment_form.is_valid():
            comment = comment_form.save(commit=False)
            comment.request = consultation
            comment.author = request.user
            comment.save()
            messages.success(request, 'Yorum eklendi.')
            return redirect('consultations:detail', pk=consultation.pk)
    else:
        comment_form = ConsultationCommentForm()

    return render(
        request,
        'consultations/detail.html',
        {
            'consultation': consultation,
            'comment_form': comment_form,
            'can_review': can_review_consultation(request.user, consultation),
        },
    )


@login_required
def consultation_review(request, pk):
    consultation = get_object_or_404(ConsultationRequest, pk=pk)
    if not can_review_consultation(request.user, consultation):
        raise PermissionDenied

    if request.method == 'POST':
        form = ConsultationReviewForm(request.POST, instance=consultation)
        if form.is_valid():
            try:
                update_consultation_review(consultation, request.user, form.cleaned_data)
            except ValidationError as exc:
                form.add_error(None, exc)
            else:
                messages.success(request, 'Başvuru değerlendirmesi güncellendi.')
                return redirect('consultations:detail', pk=consultation.pk)
    else:
        form = ConsultationReviewForm(instance=consultation)

    return render(
        request,
        'consultations/review.html',
        {
            'consultation': consultation,
            'form': form,
        },
    )

