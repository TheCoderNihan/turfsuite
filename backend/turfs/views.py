# decides what data the user can access and what operations they can perform

from rest_framework import generics  # generics contains ready-made API view classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.exceptions import PermissionDenied

from accounts.permissions import IsTurfOwner

from .models import Turf
from .serializers import TurfSerializer
from .permissions import TurfAccessPermission

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.shortcuts import get_object_or_404

from accounts.permissions import IsAdministrator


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

        if user.role == 'TURF_OWNER':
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

        return Turf.objects.filter( status = Turf.Status.APPROVED )


class TurfApprovalView( APIView ):

    permission_classes = [IsAdministrator]  # Restricts the endpoint to administrators

    def patch( self, request, pk ):

        turf = get_object_or_404( Turf, pk=pk )  # 	Retrieves the turf or returns 404

        if turf.status != Turf.Status.PENDING:  # Prevents processing an already processed turf
            return Response(
                {
                    "detail": "Only pending turfs can be approved"
                },
                status = status.HTTP_400_BAD_REQUEST
            )

        turf.status = Turf.Status.APPROVED  # Approves the listing
        turf.save()  # Saves the status change to the database

        serializer = TurfSerializer(turf)  # Converts the updated turf into JSON
        return Response(serializer.data, status = status.HTTP_200_OK)


class TurfRejectionView( APIView ):

    permission_classes = [IsAdministrator]  # Restricts the endpoint to administrators

    def patch( self, request, pk):

        turf = get_object_or_404( Turf, pk=pk )  # 	Retrieves the turf or returns 404

        if turf.status != Turf.Status.PENDING:
            return Response(
                {
                    "detail": "Only pending turfs can be rejected"
                },
                status = status.HTTP_400_BAD_REQUEST
            )
        
        turf.status = Turf.Status.REJECTED  # 	Rejects the listing
        turf.save()  # Saves the status change to the database

        serializer = TurfSerializer(turf)  # Converts the updated turf into JSON
        return Response(serializer.data, status = status.HTTP_200_OK)
