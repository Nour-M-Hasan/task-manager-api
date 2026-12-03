from rest_framework import serializers
from .models import Category, Task

class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ["id", "name", "owner"]
        read_only_fields = ["owner"]

class TaskSerializer(serializers.ModelSerializer):
    class Meta:
        model = Task
        fields = [
            "id", "title", "description", "status", "priority",
            "due_date", "category", "owner", "created_at", "updated_at",
        ]
        read_only_fields = ["owner", "created_at", "updated_at"]


    def validate_title(self, value):
        if len(value.strip()) < 3:
            raise serializers.ValidationError(
                " short title"
            )
        return value

    def validate_category(self, value):
        request = self.context["request"]
        if value is not None and value.owner != request.user:
            raise serializers.ValidationError("Invalid category.")
        return value