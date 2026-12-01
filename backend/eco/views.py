import hashlib

from django.contrib.auth import get_user_model
from django.db.models import Count, Exists, OuterRef, Q, Sum
from django.utils import timezone
from rest_framework import generics, permissions, status, viewsets
from rest_framework.authtoken.models import Token
from rest_framework.decorators import action, api_view, permission_classes
from rest_framework.response import Response

from .models import Activity, Badge, Category, Completion
from .serializers import (
    ActivitySerializer,
    BadgeSerializer,
    CategorySerializer,
    CompletionSerializer,
    ProfileSerializer,
    RegisterSerializer,
)

User = get_user_model()


# ---------------------------------------------------------------- Auth
class RegisterView(generics.CreateAPIView):
    serializer_class = RegisterSerializer
    permission_classes = [permissions.AllowAny]

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        token, _ = Token.objects.get_or_create(user=user)
        return Response({"token": token.key}, status=status.HTTP_201_CREATED)


# ---------------------------------------------------------------- Profil
class MeView(generics.RetrieveUpdateAPIView):
    serializer_class = ProfileSerializer

    def get_object(self):
        return self.request.user.profile


# ---------------------------------------------------------------- Catalogue
class CategoryViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = CategorySerializer

    def get_queryset(self):
        return Category.objects.annotate(
            activity_count=Count("activities", filter=Q(activities__is_active=True))
        )


def annotate_for_user(qs, user):
    today = timezone.localdate()
    mine = Completion.objects.filter(user=user, activity=OuterRef("pk"))
    return qs.annotate(
        done_today=Exists(mine.filter(created_at__date=today)),
        times_done=Count("completions", filter=Q(completions__user=user)),
    )


class ActivityViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = ActivitySerializer

    def get_queryset(self):
        qs = Activity.objects.filter(is_active=True).select_related("category")
        category = self.request.query_params.get("category")
        if category:
            qs = qs.filter(category__slug=category)
        return annotate_for_user(qs, self.request.user)

    @action(detail=True, methods=["post"])
    def complete(self, request, pk=None):
        """Appuyer sur le beau bouton ! Une même activité compte une fois par jour."""
        activity = self.get_object()
        if activity.done_today:
            return Response(
                {"detail": "Déjà fait aujourd'hui, bravo ! Reviens demain 🌱"},
                status=status.HTTP_400_BAD_REQUEST,
            )
        profile = request.user.profile
        before = set(b.id for b in unlocked_badges(request.user))
        old_level = profile.level_info["number"]

        Completion.objects.create(user=request.user, activity=activity, points=activity.points)
        profile.points += activity.points
        profile.save(update_fields=["points"])

        new_badges = [b for b in unlocked_badges(request.user) if b.id not in before]
        return Response(
            {
                "points_earned": activity.points,
                "co2_saved": float(activity.co2_saved),
                "level_up": profile.level_info["number"] > old_level,
                "new_badges": [{"name": b.name, "icon": b.icon, "color": b.color} for b in new_badges],
                "profile": ProfileSerializer(profile).data,
            },
            status=status.HTTP_201_CREATED,
        )


class CompletionViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = CompletionSerializer

    def get_queryset(self):
        return Completion.objects.filter(user=self.request.user).select_related("activity__category")[:50]


# ---------------------------------------------------------------- Badges
def badge_progress(badge, user):
    profile = user.profile
    if badge.rule == Badge.Rule.POINTS:
        value = profile.points
    elif badge.rule == Badge.Rule.ACTIONS:
        value = user.completions.count()
    elif badge.rule == Badge.Rule.STREAK:
        value = profile.streak
    else:
        value = user.completions.filter(activity__category=badge.category).count()
    return min(value, badge.threshold)


def unlocked_badges(user):
    return [b for b in Badge.objects.all() if badge_progress(b, user) >= b.threshold]


@api_view(["GET"])
def badges(request):
    result = []
    for b in Badge.objects.select_related("category"):
        p = badge_progress(b, request.user)
        b.progress = round(p * 100 / b.threshold) if b.threshold else 100
        b.unlocked = p >= b.threshold
        result.append(b)
    return Response(BadgeSerializer(result, many=True).data)


# ---------------------------------------------------------------- Défi du jour
@api_view(["GET"])
def daily_challenge(request):
    ids = list(Activity.objects.filter(is_active=True).order_by("id").values_list("id", flat=True))
    if not ids:
        return Response(None)
    seed = int(hashlib.md5(str(timezone.localdate()).encode()).hexdigest(), 16)
    activity = annotate_for_user(
        Activity.objects.select_related("category").filter(pk=ids[seed % len(ids)]), request.user
    ).first()
    return Response(ActivitySerializer(activity).data)


# ---------------------------------------------------------------- Classement & stats
@api_view(["GET"])
def leaderboard(request):
    top = (
        User.objects.select_related("profile")
        .filter(is_active=True)
        .order_by("-profile__points", "username")[:20]
    )
    data = [
        {
            "rank": i + 1,
            "username": u.username,
            "name": u.first_name or u.username,
            "points": u.profile.points,
            "avatar_icon": u.profile.avatar_icon,
            "avatar_color": u.profile.avatar_color,
            "level": u.profile.level_info["name"],
            "is_me": u.pk == request.user.pk,
        }
        for i, u in enumerate(top)
    ]
    return Response(data)


@api_view(["GET"])
@permission_classes([permissions.AllowAny])
def community_stats(request):
    agg = Completion.objects.aggregate(actions=Count("id"), co2=Sum("activity__co2_saved"))
    return Response(
        {
            "members": User.objects.filter(is_active=True).count(),
            "actions": agg["actions"] or 0,
            "co2_saved": float(agg["co2"] or 0),
            "today": Completion.objects.filter(created_at__date=timezone.localdate()).count(),
        }
    )
