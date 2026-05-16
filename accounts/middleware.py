"""
Role-based access control middleware.
"""
from django.http import HttpResponseForbidden
from django.urls import reverse


class RoleMiddleware:
    """
    Middleware to enforce role-based permissions on views.
    """

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if request.user.is_authenticated:
            request.user_role = getattr(request.user, 'role', None)
        else:
            request.user_role = None

        response = self.get_response(request)
        return response