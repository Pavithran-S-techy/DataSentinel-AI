
from rest_framework import serializers
from .models import Project, ProjectMember
from accounts.models import User


class ProjectSerializer(serializers.ModelSerializer):
 
    created_by = serializers.StringRelatedField(read_only=True) # created_by attribute is in Model Project. this will return __str__() return of that of that user record which will be username instead of id number

    class Meta:
        model = Project
        fields = [
            'id',
            'name',
            'description',
            'created_by',
            'created_at',
            'updated_at'
        ]
        read_only_fields = [
            'id',
            'created_by',
            'created_at',
            'updated_at'
        ]


class ProjectMemberSerializer(serializers.ModelSerializer):

    username = serializers.CharField(
        source='user.username',
        read_only=True
    )

    email = serializers.EmailField(
        source='user.email',
        read_only=True
    ) # username and email are not attributes of Model ProjectMember, so we are creating and defining its source

    class Meta:
        model = ProjectMember
        fields = [
            'id',
            'user',
            'username',
            'email',
            'joined_at'
        ]
        read_only_fields = ['id', 'joined_at']

        def validate_user(self, user):
            project_id = self.context['view'].kwargs['project_id']

            if ProjectMember.objects.filter(
                project_id=project_id,
                user=user
            ).exists():
                raise serializers.ValidationError(
                    "This user is already a member of the project."
                )

            return user
