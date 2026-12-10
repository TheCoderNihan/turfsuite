from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password

from rest_framework import serializers

User = get_user_model()

class CustomerRegistrationSerializer (serializers.ModelSerializer):

    password = serializers.CharField(
        write_only = True,  # The password can be received by the API but will not be included in the API response
        required = True
    )

    password_confirm = serializers.CharField(
        write_only = True,
        required = True
    )

    phone_number = serializers.CharField(
        required = False,
        allow_blank = True

    )

    class Meta:
        model = User

        fields = [
            "id",
            "email",
            "password",
            "password_confirm",
            "first_name",
            "last_name",
            "phone_number",
            'role',
        ]

        read_only_fields = ['id', 'role']  # The client cannot assign a role through this serializer

    
    def validate(self, attrs):

        if attrs['password'] != attrs['password_confirm']:  # The two passwords must match
            raise serializers.ValidationError({
                'password_confirm': 'Passwords do not match.'
            })

        validate_password(attrs['password'])  # This applies Django's configured password validators
        return attrs


    def create(self, validated_data):

        validated_data.pop('password_confirm')
        password = validated_data.pop('password')

        user = User.objects.create_user(  # This uses the custom manager we created earlier. It hashes the password before saving it
            password = password,
            **validated_data  # **validated_data unpacks that dictionary into keyword arguments (kwargs)
        )
    
        return user


class UserProfileSerializer( serializers.ModelSerializer):

    class Meta:
        model = User

        fields = [
            'id',
            'email',
            'first_name',
            'last_name',
            'phone_number',
            'role',
        ]

        read_only_fields = [ # Users cannot update this in profile
            'id',
            'email',
            'role',
        ]
