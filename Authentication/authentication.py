from rest_framework.authentication import BaseAuthentication
from rest_framework.exceptions import AuthenticationFailed
from .models import APIKey

class APIKeyAuthentication(BaseAuthentication):
    def authenticate(self, request):
        print(request.headers)
        api_key = request.headers.get('X-API-KEY')
        print(api_key)
        if not api_key:
            return None  
        try:
            apikey_obj = APIKey.objects.get(key=api_key)
        except APIKey.DoesNotExist:
            raise AuthenticationFailed('Invalid API Key')

        return (apikey_obj.user, None)
