import django_filters
from django_filters import rest_framework as filters
from .models import Call

class CallFilter(filters.FilterSet):
    start_date = filters.DateTimeFilter(field_name='start_time', lookup_expr='gte')
    end_date = filters.DateTimeFilter(field_name='start_time', lookup_expr='lte')
    direction = filters.ChoiceFilter(choices=Call.DIRECTION_CHOICES)
    status = filters.ChoiceFilter(choices=Call.STATUS_CHOICES)
    min_duration = filters.NumberFilter(field_name='duration', lookup_expr='gte')
    max_duration = filters.NumberFilter(field_name='duration', lookup_expr='lte')
    user = filters.UUIDFilter(field_name='user__id')
    tags = filters.CharFilter(field_name='tags__name', lookup_expr='icontains')
    
    class Meta:
        model = Call
        fields = ['direction', 'status', 'user', 'start_date', 'end_date', 'min_duration', 'max_duration', 'tags'] 