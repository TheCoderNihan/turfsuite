from rest_framework.permissions import BasePermission

class IsCustomer( BasePermission ):  # inherits from DRF BasePermission so class becomes a custom permission class
    
    message = "Only customer can access this resource"

    def has_permission(self, request, view): # has_permission decide whether a request is allowed to access a view

        return(  # All 3 conditions must be true
            request.user
            and request.user.is_authenticated
            and request.user.role == 'CUSTOMER'
        )


class IsTurfOwner( BasePermission ):

    message = "Only turf owners can access this resource."
    def has_permission(self, request, view):

        return(
            request.user
            and request.user.is_authenticated
            and request.user.role == 'TURF_OWNER'
        )

class IsAdministrator( BasePermission ):

    message = "Only administrators can access this resource."

    def has_permission(self, request, view):

        return (
            request.user
            and request.user.is_authenticated
            and request.user.role == 'ADMIN'
        )


class IsTurfOwnerOrAdmin( BasePermission ):

    message = "Only turf owners or administrators can access this resource."

    def has_permission(self, request, view):

        return (
            request.user
            and request.user.is_authenticated
            and request.user.role in ['TURF_OWNER', 'ADMIN']
        )
