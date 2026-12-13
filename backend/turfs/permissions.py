# decides whether a user is allowed to perform an operation

from rest_framework.permissions import BasePermission, SAFE_METHODS  # S_M is a predefined tuple containing ('GET', 'HEAD', 'OPTIONS')


class TurfAccessPermission( BasePermission ):

    def has_permission(self, request, view):  # Only authenticated users can access this view.

        return (
            request.user
            and request.user.is_authenticated
        )

    def has_object_permission( self, request, view, obj):

        user = request.user

        if user.role == 'ADMIN':  # Administrators can access all turfs
            return True

        if obj.owner_id == user.id:  # Owners can access their own turfs
            return True

        if request.method in SAFE_METHODS:  # Other authenticated users can only view approved turfs
            return obj.status == 'APPROVED'
        
        # Other users cannot modify or delete this turf
        return False
