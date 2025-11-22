from rest_framework import serializers
from .models import Call, CallTag, CallRecording
from accounts.models import Business, User

class CallTagSerializer(serializers.ModelSerializer):
    class Meta:
        model = CallTag
        fields = ['id', 'name']

class CallRecordingSerializer(serializers.ModelSerializer):
    class Meta:
        model = CallRecording
        fields = ['id', 'file', 'file_format', 'sample_rate', 'channels', 'bitrate']

class CallSerializer(serializers.ModelSerializer):
    tags = CallTagSerializer(many=True, read_only=True)
    recording = CallRecordingSerializer(read_only=True)
    user_name = serializers.CharField(source='user.get_full_name', read_only=True)
    tag_names = serializers.ListField(
        child=serializers.CharField(max_length=50),
        write_only=True,
        required=False
    )
    
    class Meta:
        model = Call
        fields = [
            'id', 'phone_number', 'direction', 'duration', 'file_path',
            'file_size', 'start_time', 'end_time', 'status', 'notes',
            'created_at', 'updated_at', 'tags', 'recording', 'user_name',
            'tag_names'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at', 'business', 'user']
    
    def create(self, validated_data):
        tag_names = validated_data.pop('tag_names', [])
        call = Call.objects.create(**validated_data)
        
        # Create tags
        for tag_name in tag_names:
            CallTag.objects.create(call=call, name=tag_name)
        
        return call
    
    def update(self, instance, validated_data):
        tag_names = validated_data.pop('tag_names', None)
        
        # Update call fields
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()
        
        # Update tags if provided
        if tag_names is not None:
            instance.tags.all().delete()
            for tag_name in tag_names:
                CallTag.objects.create(call=instance, name=tag_name)
        
        return instance

class CallListSerializer(serializers.ModelSerializer):
    """Lightweight serializer for call list views"""
    tags = serializers.StringRelatedField(many=True)
    user_name = serializers.CharField(source='user.get_full_name', read_only=True)
    
    class Meta:
        model = Call
        fields = [
            'id', 'phone_number', 'direction', 'duration', 'start_time',
            'status', 'user_name', 'tags', 'file_size'
        ] 