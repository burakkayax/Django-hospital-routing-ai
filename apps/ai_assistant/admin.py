from django.contrib import admin

from .models import AIAnalysisLog


@admin.register(AIAnalysisLog)
class AIAnalysisLogAdmin(admin.ModelAdmin):
    list_display = (
        'id',
        'request',
        'suggested_department_name',
        'suggested_priority',
        'confidence',
        'success',
        'created_at',
    )
    list_filter = ('success', 'suggested_department_name', 'suggested_priority', 'created_at')
    search_fields = ('input_text', 'summary', 'suggested_reply', 'error_message')
    autocomplete_fields = ('request',)
    readonly_fields = ('created_at',)

