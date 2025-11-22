from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import Business, User

@admin.register(Business)
class BusinessAdmin(admin.ModelAdmin):
    list_display = ['name', 'subscription_plan', 'storage_limit', 'storage_used', 'is_active', 'created_at']
    list_filter = ['subscription_plan', 'is_active', 'created_at']
    search_fields = ['name']
    readonly_fields = ['id', 'created_at', 'updated_at']

@admin.register(User)
class CustomUserAdmin(UserAdmin):
    list_display = ['username', 'email', 'first_name', 'last_name', 'business', 'role', 'is_recording_enabled']
    list_filter = ['role', 'is_recording_enabled', 'business', 'is_active', 'is_staff']
    search_fields = ['username', 'email', 'first_name', 'last_name']
    readonly_fields = ['id', 'created_at', 'updated_at']
    
    fieldsets = UserAdmin.fieldsets + (
        ('Business Information', {'fields': ('business', 'phone', 'role', 'is_recording_enabled')}),
    )
    
    add_fieldsets = UserAdmin.add_fieldsets + (
        ('Business Information', {'fields': ('business', 'phone', 'role', 'is_recording_enabled')}),
    ) 