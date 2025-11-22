from django.contrib import admin
from .models import Call, CallTag, CallRecording

class CallTagInline(admin.TabularInline):
    model = CallTag
    extra = 1

@admin.register(Call)
class CallAdmin(admin.ModelAdmin):
    list_display = ['phone_number', 'direction', 'user', 'business', 'duration', 'status', 'start_time', 'created_at']
    list_filter = ['direction', 'status', 'business', 'created_at', 'start_time']
    search_fields = ['phone_number', 'notes', 'user__username', 'user__first_name', 'user__last_name']
    readonly_fields = ['id', 'created_at', 'updated_at']
    inlines = [CallTagInline]
    
    def get_queryset(self, request):
        return super().get_queryset(request).select_related('user', 'business')

@admin.register(CallRecording)
class CallRecordingAdmin(admin.ModelAdmin):
    list_display = ['call', 'file_format', 'sample_rate', 'channels', 'bitrate', 'created_at']
    list_filter = ['file_format', 'sample_rate', 'channels', 'created_at']
    search_fields = ['call__phone_number']
    readonly_fields = ['id', 'created_at']
    
    def get_queryset(self, request):
        return super().get_queryset(request).select_related('call') 