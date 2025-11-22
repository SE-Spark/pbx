from django.db import models
from django.contrib.auth import get_user_model
from accounts.models import Business
import uuid

User = get_user_model()

class Call(models.Model):
    DIRECTION_CHOICES = [
        ('inbound', 'Inbound'),
        ('outbound', 'Outbound'),
    ]
    
    STATUS_CHOICES = [
        ('recording', 'Recording'),
        ('processing', 'Processing'),
        ('completed', 'Completed'),
        ('failed', 'Failed'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    business = models.ForeignKey(Business, on_delete=models.CASCADE, related_name='calls')
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='calls')
    phone_number = models.CharField(max_length=20)
    direction = models.CharField(max_length=10, choices=DIRECTION_CHOICES)
    duration = models.IntegerField(default=0)  # in seconds
    file_path = models.CharField(max_length=500, blank=True)
    file_size = models.BigIntegerField(default=0)
    start_time = models.DateTimeField()
    end_time = models.DateTimeField(null=True, blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='recording')
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'calls'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.phone_number} - {self.direction} - {self.user.username}"

class CallTag(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    call = models.ForeignKey(Call, on_delete=models.CASCADE, related_name='tags')
    name = models.CharField(max_length=50)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'call_tags'
        unique_together = ['call', 'name']
    
    def __str__(self):
        return f"{self.call.phone_number} - {self.name}"

class CallRecording(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    call = models.OneToOneField(Call, on_delete=models.CASCADE, related_name='recording')
    file = models.FileField(upload_to='recordings/')
    file_format = models.CharField(max_length=10, default='wav')
    sample_rate = models.IntegerField(default=8000)
    channels = models.IntegerField(default=1)
    bitrate = models.IntegerField(default=128)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'call_recordings'
    
    def __str__(self):
        return f"Recording for {self.call.phone_number}" 