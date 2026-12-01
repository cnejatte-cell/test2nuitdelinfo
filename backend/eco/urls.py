from django.urls import include, path
from rest_framework.authtoken.views import obtain_auth_token
from rest_framework.routers import DefaultRouter

from . import views

router = DefaultRouter()
router.register("categories", views.CategoryViewSet, basename="category")
router.register("activities", views.ActivityViewSet, basename="activity")
router.register("completions", views.CompletionViewSet, basename="completion")

urlpatterns = [
    path("auth/register/", views.RegisterView.as_view()),
    path("auth/login/", obtain_auth_token),
    path("me/", views.MeView.as_view()),
    path("badges/", views.badges),
    path("daily-challenge/", views.daily_challenge),
    path("leaderboard/", views.leaderboard),
    path("stats/", views.community_stats),
    path("", include(router.urls)),
]
