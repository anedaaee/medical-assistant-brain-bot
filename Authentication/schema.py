from drf_spectacular.extensions import OpenApiAuthenticationExtension

class ApiKeyScheme(OpenApiAuthenticationExtension):
    target_class = 'Authentication.authentication.APIKeyAuthentication'  # مسیر کامل کلاس شما
    name = 'ApiKeyAuth'

    def get_security_definition(self, auto_schema):
        return {
            'type': 'apiKey',
            'in': 'header',
            'name': 'X-API-KEY',
        }
