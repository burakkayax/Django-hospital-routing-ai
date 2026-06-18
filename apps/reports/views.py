from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.views.generic import TemplateView

from apps.accounts.permissions import can_access_staff_area

from .services import dashboard_stats


class DashboardView(LoginRequiredMixin, UserPassesTestMixin, TemplateView):
    template_name = 'reports/dashboard.html'

    def test_func(self):
        return can_access_staff_area(self.request.user)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['stats'] = dashboard_stats(self.request.user)
        return context

