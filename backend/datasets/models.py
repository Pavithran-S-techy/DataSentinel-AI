
from django.db import models
from django.conf import settings


class Dataset(models.Model):

    project = models.ForeignKey(
        'projects.Project',
        on_delete=models.CASCADE,
        related_name='datasets'
    )

    name = models.CharField(max_length=150)
    description = models.TextField(blank=True)

    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE
    )

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name


class DatasetVersion(models.Model):

    dataset = models.ForeignKey(
        Dataset,
        on_delete=models.CASCADE,
        related_name='versions'
    )

    version_number = models.IntegerField()

    file = models.FileField(upload_to='datasets/')

    uploaded_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE
    )

    uploaded_at = models.DateTimeField(auto_now_add=True)

    profile = models.JSONField(null=True, blank=True)
    profiled_at = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return f"{self.dataset.name} - Version {self.version_number}"

# Data Quality Assessment

class QualityAssessment(models.Model):
    dataset_version = models.ForeignKey(
        DatasetVersion,
        on_delete=models.CASCADE,
        related_name='quality_assessments'
    )

    quality_score = models.FloatField()
    total_issues = models.IntegerField(default=0)
    summary = models.JSONField(default=dict, blank=True)

    assessed_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Quality Assessment - {self.dataset_version}"


class QualityIssue(models.Model):

    DIMENSION_CHOICES = [
        ('completeness', 'Completeness'),
        ('uniqueness', 'Uniqueness'),
        ('validity', 'Validity'),
        ('consistency', 'Consistency'),
    ]

    assessment = models.ForeignKey(
        QualityAssessment,
        on_delete=models.CASCADE,
        related_name='issues'
    )

    dimension = models.CharField(
        max_length=20,
        choices=DIMENSION_CHOICES
    )

    column_name = models.CharField(max_length=150, blank=True)
    description = models.TextField()
    affected_rows = models.IntegerField(default=0)

    def __str__(self):
        return f"{self.dimension} - {self.column_name}"
