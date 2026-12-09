
from rest_framework.permissions import BasePermission, SAFE_METHODS


class IsProjectOwnerOrReadOnly(BasePermission):

    def has_object_permission(self, request, view, obj):

        if request.method in SAFE_METHODS:
            return (
                obj.created_by == request.user
                or obj.members.filter(user=request.user).exists()
            )

        return obj.created_by == request.user
