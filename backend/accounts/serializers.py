from rest_framework import serializers
from django.contrib.auth import get_user_model
from .models import Business

User = get_user_model()

class UserSerializer(serializers.ModelSerializer):
    business_name = serializers.CharField(source='business.name', read_only=True)
    
    class Meta:
        model = User
        fields = [
            'id', 'username', 'email', 'first_name', 'last_name',
            'phone', 'role', 'is_recording_enabled', 'business_name',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']

class BusinessSerializer(serializers.ModelSerializer):
    users_count = serializers.SerializerMethodField()
    
    class Meta:
        model = Business
        fields = [
            'id', 'name', 'subscription_plan', 'storage_limit',
            'storage_used', 'is_active', 'users_count', 'created_at'
        ]
        read_only_fields = ['id', 'created_at']
    
    def get_users_count(self, obj):
        return obj.users.count() 