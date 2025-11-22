from rest_framework import permissions

class IsBusinessMember(permissions.BasePermission):
    """
    Custom permission to only allow access to users who belong to the same business.
    """
    
    def has_permission(self, request, view):
        return request.user.is_authenticated and hasattr(request.user, 'business')
    
    def has_object_permission(self, request, view, obj):
        # Check if the object belongs to the same business as the user
        if hasattr(obj, 'business'):
            return obj.business == request.user.business
        return False 