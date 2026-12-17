
from django.urls import path

from .views import (
    DatasetListCreateView,
    DatasetDetailView,
    DatasetVersionListCreateView,
    DatasetVersionProfileView,
    DatasetVersionQualityView,
)

urlpatterns = [

    path(
        '',
        DatasetListCreateView.as_view(),
        name='dataset-list-create'
    ),

    path(
        '<int:pk>/',
        DatasetDetailView.as_view(),
        name='dataset-detail'
    ),

    path(
        '<int:dataset_id>/versions/',
        DatasetVersionListCreateView.as_view(),
        name='dataset-versions'
    ),

    path(
        '<int:dataset_id>/versions/<int:version_id>/profile/',
        DatasetVersionProfileView.as_view(),
        name='dataset-version-profile'
    ),

    path(
    '<int:dataset_id>/versions/<int:version_id>/quality/',
    DatasetVersionQualityView.as_view(),
    name='dataset-version-quality'
    ),

]