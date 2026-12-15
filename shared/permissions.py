from rest_framework.permissions import SAFE_METHODS, BasePermission
from rest_framework.request import Request


class IsOwnerOrReadOnly(BasePermission):
    """
    Allows access only to owners.
    """

    owner_field = "user"

    def has_object_permission(self, request: Request, view, obj):
        if request.method in SAFE_METHODS:
            return True

        owner = getattr(obj, self.owner_field, None)

        return owner == request.user


class IsAuthenticatedAndVerified(BasePermission):
    """
    Allows access only authenticated and verified users.
    """

    def has_permission(self, request, view):
        return bool(
            request.user
            and request.user.is_authenticated
            and request.user.is_verified
        )
