from django.shortcuts import render

# Create your views here.
from django.shortcuts import render
import secrets
from django.contrib.auth import authenticate
from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status,serializers
from .models import APIKey
from drf_spectacular.utils import extend_schema
class LoginSerializer(serializers.Serializer):
    username = serializers.CharField()
    password = serializers.CharField()

@extend_schema(request=LoginSerializer, responses={200: serializers.DictField()})
@api_view(['POST'])
def get_apikey(request):
    serializer = LoginSerializer(data=request.data)
    if serializer.is_valid():
        user = authenticate(
            username=serializer.validated_data['username'],
            password=serializer.validated_data['password']
        )
        if user is not None and user.is_staff:
            apikey_obj, created = APIKey.objects.get_or_create(user=user)
            if not apikey_obj.key:
                apikey_obj.key = secrets.token_hex(20)
                apikey_obj.save()

            return Response({'api_key': apikey_obj.key})
        else:
            return Response({'error': 'Invalid credentials or not admin'}, status=status.HTTP_401_UNAUTHORIZED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

@extend_schema(request=LoginSerializer, responses={200: serializers.DictField()})
@api_view(['POST'])
def regenerate_apikey(request):
    serializer = LoginSerializer(data=request.data)
    if serializer.is_valid():
        user = authenticate(
            username=serializer.validated_data['username'],
            password=serializer.validated_data['password']
        )
        if user is not None and user.is_staff:
            APIKey.objects.filter(user=user).delete()
            
            new_key = secrets.token_hex(20)
            apikey_obj = APIKey.objects.create(user=user, key=new_key)
            
            return Response({'api_key': apikey_obj.key})
        else:
            return Response({'error': 'Invalid credentials or not admin'}, status=status.HTTP_401_UNAUTHORIZED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)