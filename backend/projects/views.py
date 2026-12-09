
from rest_framework import generics
from rest_framework.permissions import IsAuthenticated
from rest_framework.exceptions import PermissionDenied
from django.db.models import Q
from django.shortcuts import get_object_or_404

from .models import Project, ProjectMember
from .serializers import ProjectSerializer, ProjectMemberSerializer
from .permissions import IsProjectOwnerOrReadOnly


# 1. List all projects and create a new project
class ProjectListCreateView(generics.ListCreateAPIView):

    serializer_class = ProjectSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        user = self.request.user

        return Project.objects.filter(
            Q(created_by=user) | Q(members__user=user)
        ).distinct()

    def perform_create(self, serializer):
        project = serializer.save(created_by=self.request.user)

        ProjectMember.objects.create(
            project=project,
            user=self.request.user,
            added_by=self.request.user
        )


# 2. Retrieve, update and delete a project
class ProjectDetailView(generics.RetrieveUpdateDestroyAPIView):

    serializer_class = ProjectSerializer
    permission_classes = [IsAuthenticated, IsProjectOwnerOrReadOnly]

    def get_queryset(self):
        user = self.request.user

        return Project.objects.filter(
            Q(created_by=user) | Q(members__user=user)
        ).distinct()


# 3. List project members and add a new member
class ProjectMemberListCreateView(generics.ListCreateAPIView):

    serializer_class = ProjectMemberSerializer
    permission_classes = [IsAuthenticated]

    def get_project(self):
        return get_object_or_404(
            Project,
            id=self.kwargs['project_id'],
            created_by=self.request.user
        )

    def get_queryset(self):
        project = self.get_project()

        return ProjectMember.objects.filter(
            project=project
        ).select_related('user')

    def perform_create(self, serializer):
        project = self.get_project()

        serializer.save(
            project=project,
            added_by=self.request.user
        )
