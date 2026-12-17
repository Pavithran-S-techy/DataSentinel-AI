
from django.contrib import admin
from .models import Dataset, DatasetVersion, QualityAssessment, QualityIssue


class DatasetVersionInline(admin.TabularInline):
    model = DatasetVersion
    extra = 0

@admin.register(Dataset)
class DatasetAdmin(admin.ModelAdmin):

    list_display = (
        'id',
        'name',
        'project',
        'created_by',
        'created_at'
    )

    search_fields = ('name',)
    list_filter = ('created_at',)

    inlines = [DatasetVersionInline]

@admin.register(DatasetVersion)
class DatasetVersionAdmin(admin.ModelAdmin):

    list_display = (
        'id',
        'dataset',
        'version_number',
        'uploaded_by',
        'uploaded_at'
    )

@admin.register(QualityAssessment)
class QualityAssessmentAdmin(admin.ModelAdmin):
    list_display = (
        'id',
        'dataset_version',
        'quality_score',
        'total_issues',
        'assessed_at'
    )

@admin.register(QualityIssue)
class QualityIssueAdmin(admin.ModelAdmin):
    list_display = (
        'id',
        'assessment',
        'dimension',
        'column_name',
        'affected_rows'
    )