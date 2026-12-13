from rest_framework import serializers
from .models import Turf

class TurfSerializer( serializers.ModelSerializer ):  # ModelSerializer automatically generates serializer fields based on the Django model

    owner = serializers.ReadOnlyField( source='owner.email' )

    class Meta:  # Tells DRF which db model the serializer should work with
        model = Turf

        fields = [  # which model fields should appear in the API
            'id',
            'owner',
            'name',
            'description',
            'address',
            'city',
            'district',
            'state',
            'pincode',
            'sport_type',
            'surface_type',
            'price_per_hour',
            'status',
            'created_at',
            'updated_at',
        ]

        read_only_fields = [  # cannot be modified through incoming API data
            'id',
            'owner',
            'status',
            'created_at',
            'updated_at',
        ]
 