from django.contrib import admin

from .models import ConsultationComment, ConsultationRequest, StatusHistory


@admin.register(ConsultationRequest)
class ConsultationRequestAdmin(admin.ModelAdmin):
    list_display = (
        'id',
        'title',
        'patient',
        'suggested_department',
        'final_department',
        'suggested_priority',
        'final_priority',
        'status',
        'assigned_staff',
        'created_at',
    )
    list_filter = (
        'status',
        'suggested_priority',
        'final_priority',
        'suggested_department',
        'final_department',
        'created_at',
    )
    search_fields = ('title', 'symptoms_text', 'patient__username', 'assigned_staff__username')
    autocomplete_fields = ('patient', 'assigned_staff', 'suggested_department', 'final_department')
    readonly_fields = ('created_at', 'updated_at')


@admin.register(ConsultationComment)
class ConsultationCommentAdmin(admin.ModelAdmin):
    list_display = ('request', 'author', 'created_at')
    search_fields = ('text', 'author__username', 'request__title')
    list_filter = ('created_at',)
    autocomplete_fields = ('request', 'author')


@admin.register(StatusHistory)
class StatusHistoryAdmin(admin.ModelAdmin):
    list_display = ('request', 'old_status', 'new_status', 'changed_by', 'created_at')
    list_filter = ('old_status', 'new_status', 'created_at')
    search_fields = ('request__title', 'note', 'changed_by__username')
    autocomplete_fields = ('request', 'changed_by')

