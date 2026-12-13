# decides what data the user can access and what operations they can perform

from rest_framework import generics  # generics contains ready-made API view classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.exceptions import PermissionDenied

from accounts.permissions import IsTurfOwner

from .models import Turf
from .serializers import TurfSerializer
from .permissions import TurfAccessPermission


class TurfListCreateView( generics.ListCreateAPIView ):  # GET and POST

    serializer_class = TurfSerializer

    def get_permissions( self ):

        if self.request.method ==  'POST':
            return[IsTurfOwner()]  # Only turf owners can create turf listings
        
        return[IsAuthenticated()]  # Any authenticated user can request the list

    def get_queryset( self ):  # get_queryset() method determines which records the user can see

        user = self.request.user

        if user.role == 'ADMIN':  # Admin can see all turfs
            return Turf.objects.all()

        if user.role == 'TURF_OWNWER':
            return Turf.objects.filter( owner = user )  # owner sees only their own listings
        
        # Customers can see only approved turfs
        return Turf.objects.filter( status = Turf.Status.APPROVED )

    # This method runs when a new turf is being created
    def perform_create( self, serializer ):  # perform_create() method assigns ownership automatically

        if self.request.user.role != 'TURF_OWNER':
            raise PermissionDenied(
                "Only turf owners can create turf listings"
            )
        
        serializer.save( owner = self.request.user )  # saves the new turf and automatically assigns the currently authenticated user as its owner
    

class TurfDetailView (generics.RetrieveUpdateDestroyAPIView ):  # GET, PUT, PATCH, DELETE

    serializer_class = TurfSerializer
    permission_classes = [TurfAccessPermission]

    def get_queryset( self ):  # get_queryset() method determines which records the user can see

        user = self.request.user

        if user.role == 'ADMIN':
            return Turf.objects.all()

        if user.role == 'TURF_OWNER':
            return Turf.objects.filter ( owner = user )

        return Turf.object.filter( status = Turf.Status.APPROVED )