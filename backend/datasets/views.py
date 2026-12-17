
from rest_framework.generics import (
    ListCreateAPIView,
    RetrieveAPIView
)

from rest_framework.permissions import IsAuthenticated
from rest_framework.exceptions import PermissionDenied

from django.db.models import Q

from .models import Dataset, DatasetVersion
from .serializers import (
    DatasetSerializer,
    DatasetVersionSerializer
)

# imports for profiling
from django.shortcuts import get_object_or_404
from django.utils import timezone
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status

from .profiling import profile_csv

# imports for quality checking

from .models import QualityAssessment, QualityIssue
from .quality import assess_csv

# 1. List datasets and create a dataset

class DatasetListCreateView(ListCreateAPIView):

    serializer_class = DatasetSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):

        user = self.request.user

        return Dataset.objects.filter(
            Q(project__created_by=user) |
            Q(project__members__user=user)
        ).distinct()

    def perform_create(self, serializer):

        project = serializer.validated_data['project']

        if not (
            project.created_by == self.request.user
            or project.members.filter(user=self.request.user).exists()
        ):
            raise PermissionDenied(
                "You do not have access to this project."
            )

        serializer.save(created_by=self.request.user)


# 2. View a specific dataset

class DatasetDetailView(RetrieveAPIView):

    serializer_class = DatasetSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):

        user = self.request.user

        return Dataset.objects.filter(
            Q(project__created_by=user) |
            Q(project__members__user=user)
        ).distinct()


# 3. List dataset versions and upload a new version

class DatasetVersionListCreateView(ListCreateAPIView):

    serializer_class = DatasetVersionSerializer
    permission_classes = [IsAuthenticated]

    def get_dataset(self):

        user = self.request.user

        try:
            return Dataset.objects.get(
                id=self.kwargs['dataset_id'],
                project__in=(
                    Dataset.objects.filter(
                        Q(project__created_by=user) |
                        Q(project__members__user=user)
                    ).values('project')
                )
            )

        except Dataset.DoesNotExist:
            raise PermissionDenied(
                "You do not have access to this dataset."
            )

    def get_queryset(self):

        dataset = self.get_dataset()

        return DatasetVersion.objects.filter(
            dataset=dataset
        )

    def perform_create(self, serializer):

        dataset = self.get_dataset()

        latest_version = dataset.versions.count()

        serializer.save(
            dataset=dataset,
            version_number=latest_version + 1,
            uploaded_by=self.request.user
        )

# for dataset profiling
class DatasetVersionProfileView(APIView):

    permission_classes = [IsAuthenticated]

    def post(self, request, dataset_id, version_id):

        user = request.user

        accessible_datasets = Dataset.objects.filter(
            Q(project__created_by=user) |
            Q(project__members__user=user)
        ).distinct()

        version = get_object_or_404(
            DatasetVersion,
            id=version_id,
            dataset_id=dataset_id,
            dataset__in=accessible_datasets
        )

        try:
            result = profile_csv(version.file.path)

            version.profile = result
            version.profiled_at = timezone.now()
            version.save()

            return Response(result, status=status.HTTP_200_OK)

        except Exception as error:
            return Response(
                {"error": str(error)},
                status=status.HTTP_400_BAD_REQUEST
            )

class DatasetVersionQualityView(APIView):

    permission_classes = [IsAuthenticated]

    def post(self, request, dataset_id, version_id):

        user = request.user

        accessible_datasets = Dataset.objects.filter(
            Q(project__created_by=user) |
            Q(project__members__user=user)
        ).distinct()

        version = get_object_or_404(
            DatasetVersion,
            id=version_id,
            dataset_id=dataset_id,
            dataset__in=accessible_datasets
        )

        try:
            result = assess_csv(version.file.path)

            assessment = QualityAssessment.objects.create(
                dataset_version=version,
                quality_score=result["quality_score"],
                total_issues=result["total_issues"],
                summary=result["summary"]
            )

            for issue in result["issues"]:
                QualityIssue.objects.create(
                    assessment=assessment,
                    dimension=issue["dimension"],
                    column_name=issue["column_name"],
                    description=issue["description"],
                    affected_rows=issue["affected_rows"]
                )

            response_data = {
                "assessment_id": assessment.id,
                "quality_score": assessment.quality_score,
                "total_issues": assessment.total_issues,
                "summary": assessment.summary,
                "issues": result["issues"]
            }

            return Response(response_data, status=status.HTTP_200_OK)

        except Exception as error:
            return Response(
                {"error": str(error)},
                status=status.HTTP_400_BAD_REQUEST
            )