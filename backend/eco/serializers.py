from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from rest_framework import serializers

from .models import Activity, Badge, Category, Completion, Profile

User = get_user_model()


class CategorySerializer(serializers.ModelSerializer):
    activity_count = serializers.IntegerField(read_only=True, default=0)

    class Meta:
        model = Category
        fields = ["id", "name", "slug", "icon", "color", "activity_count"]


class ActivitySerializer(serializers.ModelSerializer):
    category = CategorySerializer(read_only=True)
    co2_saved = serializers.FloatField(read_only=True)
    done_today = serializers.BooleanField(read_only=True, default=False)
    times_done = serializers.IntegerField(read_only=True, default=0)

    class Meta:
        model = Activity
        fields = [
            "id", "title", "description", "tip", "icon", "category",
            "points", "co2_saved", "difficulty", "done_today", "times_done",
        ]


class CompletionSerializer(serializers.ModelSerializer):
    activity = serializers.SerializerMethodField()

    class Meta:
        model = Completion
        fields = ["id", "activity", "points", "created_at"]

    def get_activity(self, obj):
        a = obj.activity
        return {"id": a.id, "title": a.title, "icon": a.icon, "color": a.category.color}


class BadgeSerializer(serializers.ModelSerializer):
    unlocked = serializers.BooleanField(read_only=True)
    progress = serializers.IntegerField(read_only=True)

    class Meta:
        model = Badge
        fields = ["id", "name", "description", "icon", "color", "rule", "threshold", "unlocked", "progress"]


class ProfileSerializer(serializers.ModelSerializer):
    username = serializers.CharField(source="user.username", read_only=True)
    first_name = serializers.CharField(source="user.first_name", required=False, allow_blank=True)
    level = serializers.DictField(source="level_info", read_only=True)
    streak = serializers.IntegerField(read_only=True)
    co2_saved = serializers.FloatField(read_only=True)
    actions_count = serializers.SerializerMethodField()
    today_count = serializers.SerializerMethodField()

    class Meta:
        model = Profile
        fields = [
            "username", "first_name", "avatar_icon", "avatar_color", "points",
            "level", "streak", "co2_saved", "actions_count", "today_count",
        ]
        read_only_fields = ["points"]

    def get_actions_count(self, obj):
        return obj.user.completions.count()

    def get_today_count(self, obj):
        from django.utils import timezone
        return obj.user.completions.filter(created_at__date=timezone.localdate()).count()

    def update(self, instance, validated_data):
        user_data = validated_data.pop("user", {})
        if "first_name" in user_data:
            instance.user.first_name = user_data["first_name"]
            instance.user.save(update_fields=["first_name"])
        return super().update(instance, validated_data)


class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True)

    class Meta:
        model = User
        fields = ["username", "first_name", "password"]

    def validate_password(self, value):
        validate_password(value)
        return value

    def create(self, validated_data):
        return User.objects.create_user(**validated_data)
