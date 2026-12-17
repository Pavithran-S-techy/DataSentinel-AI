from rest_framework import serializers
from .models import Dataset, DatasetVersion


class DatasetSerializer(serializers.ModelSerializer):
    class Meta:
        model = Dataset
        fields = '__all__'
        read_only_fields = ['created_by', 'created_at']


class DatasetVersionSerializer(serializers.ModelSerializer):
    class Meta:
        model = DatasetVersion
        fields = '__all__'
        read_only_fields = ['dataset', 'version_number', 'uploaded_by', 'uploaded_at']