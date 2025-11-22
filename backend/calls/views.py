from rest_framework import viewsets, status, filters
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django_filters.rest_framework import DjangoFilterBackend
from django.http import HttpResponse, Http404
from django.utils import timezone
from django.conf import settings
from django.db.models import Avg, Count
from django.db.models.functions import TruncDate
from datetime import timedelta
import boto3
from botocore.exceptions import ClientError
import logging

from .models import Call, CallTag, CallRecording
from .serializers import CallSerializer, CallListSerializer
from .filters import CallFilter
from .permissions import IsBusinessMember

logger = logging.getLogger(__name__)

class CallViewSet(viewsets.ModelViewSet):
    permission_classes = [IsAuthenticated, IsBusinessMember]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_class = CallFilter
    search_fields = ['phone_number', 'notes', 'user__username', 'user__first_name', 'user__last_name']
    ordering_fields = ['created_at', 'start_time', 'duration']
    ordering = ['-created_at']
    
    def get_queryset(self):
        return Call.objects.filter(business=self.request.user.business).select_related('user').prefetch_related('tags')
    
    def get_serializer_class(self):
        if self.action == 'list':
            return CallListSerializer
        return CallSerializer
    
    def perform_create(self, serializer):
        serializer.save(
            business=self.request.user.business,
            user=self.request.user
        )
    
    @action(detail=True, methods=['get'])
    def download(self, request, pk=None):
        """Download call recording file"""
        call = self.get_object()
        
        if not call.file_path:
            return Response(
                {'error': 'No recording file available'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        try:
            # Generate presigned URL for S3 download
            s3_client = boto3.client('s3')
            presigned_url = s3_client.generate_presigned_url(
                'get_object',
                Params={'Bucket': settings.AWS_STORAGE_BUCKET_NAME, 'Key': call.file_path},
                ExpiresIn=3600  # 1 hour
            )
            
            return Response({'download_url': presigned_url})
            
        except ClientError as e:
            logger.error(f"Error generating download URL: {e}")
            return Response(
                {'error': 'Failed to generate download URL'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
    
    @action(detail=True, methods=['get'])
    def stream(self, request, pk=None):
        """Stream call recording"""
        call = self.get_object()
        
        if not call.file_path:
            return Response(
                {'error': 'No recording file available'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        try:
            # Generate presigned URL for streaming
            s3_client = boto3.client('s3')
            presigned_url = s3_client.generate_presigned_url(
                'get_object',
                Params={'Bucket': settings.AWS_STORAGE_BUCKET_NAME, 'Key': call.file_path},
                ExpiresIn=3600
            )
            
            return Response({'stream_url': presigned_url})
            
        except ClientError as e:
            logger.error(f"Error generating stream URL: {e}")
            return Response(
                {'error': 'Failed to generate stream URL'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
    
    @action(detail=False, methods=['get'])
    def statistics(self, request):
        """Get call statistics for the business"""
        queryset = self.get_queryset()
        
        # Date range filter
        days = int(request.query_params.get('days', 30))
        start_date = timezone.now() - timedelta(days=days)
        queryset = queryset.filter(created_at__gte=start_date)
        
        stats = {
            'total_calls': queryset.count(),
            'inbound_calls': queryset.filter(direction='inbound').count(),
            'outbound_calls': queryset.filter(direction='outbound').count(),
            'total_duration': sum(call.duration for call in queryset),
            'average_duration': queryset.aggregate(avg_duration=Avg('duration'))['avg_duration'] or 0,
            'calls_by_day': self._get_calls_by_day(queryset, days),
            'calls_by_user': self._get_calls_by_user(queryset),
            'storage_used': sum(call.file_size for call in queryset if call.file_size),
        }
        
        return Response(stats)
    
    def _get_calls_by_day(self, queryset, days):
        """Get call count by day"""
        calls_by_day = queryset.annotate(
            date=TruncDate('created_at')
        ).values('date').annotate(
            count=Count('id')
        ).order_by('date')
        
        return list(calls_by_day)
    
    def _get_calls_by_user(self, queryset):
        """Get call count by user"""
        calls_by_user = queryset.values(
            'user__username',
            'user__first_name',
            'user__last_name'
        ).annotate(
            count=Count('id')
        ).order_by('-count')
        
        return list(calls_by_user) 