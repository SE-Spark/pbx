from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import UserViewSet, BusinessViewSet

router = DefaultRouter()
router.register(r'users', UserViewSet, basename='user')
router.register(r'businesses', BusinessViewSet, basename='business')

urlpatterns = [
    path('', include(router.urls)),
] 