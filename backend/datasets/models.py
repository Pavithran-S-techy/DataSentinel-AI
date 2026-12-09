
from django.db import models
from django.conf import settings


def dataset_version_upload_path(instance, filename):
    return (
        f'datasets/project_{instance.dataset.project_id}/'
        f'dataset_{instance.dataset_id}/'
        f'version_{instance.version_number}/{filename}'
    )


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
        on_delete=models.CASCADE,
        related_name='created_datasets'
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.name


class DatasetVersion(models.Model):

    dataset = models.ForeignKey(
        Dataset,
        on_delete=models.CASCADE,
        related_name='versions'
    )

    version_number = models.PositiveIntegerField()

    file = models.FileField(
        upload_to=dataset_version_upload_path
    )

    original_filename = models.CharField(max_length=255)
    file_size = models.PositiveBigIntegerField()
    checksum = models.CharField(max_length=64)

    uploaded_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='uploaded_dataset_versions'
    )

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-version_number']

        constraints = [
            models.UniqueConstraint(
                fields=['dataset', 'version_number'],
                name='unique_dataset_version'
            )
        ]

    def __str__(self):
        return f'{self.dataset.name} - v{self.version_number}'
