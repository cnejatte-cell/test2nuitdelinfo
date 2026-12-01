"""Modèles de l'application « Oh les beaux boutons »."""
from datetime import timedelta

from django.conf import settings
from django.db import models
from django.db.models.signals import post_save
from django.dispatch import receiver
from django.utils import timezone

LEVELS = [
    (0, "Graine", "Sprout"),
    (100, "Pousse", "Leaf"),
    (300, "Arbuste", "Flower2"),
    (700, "Arbre", "TreeDeciduous"),
    (1500, "Forêt", "TreePine"),
    (3000, "Gardien·ne de la Terre", "Globe"),
]


class Category(models.Model):
    name = models.CharField("nom", max_length=60)
    slug = models.SlugField(unique=True)
    icon = models.CharField("icône (nom Lucide)", max_length=40, default="Leaf")
    color = models.CharField("couleur", max_length=9, default="#22c55e")
    order = models.PositiveSmallIntegerField(default=0)

    class Meta:
        ordering = ["order", "name"]
        verbose_name = "catégorie"

    def __str__(self):
        return self.name


class Activity(models.Model):
    class Difficulty(models.TextChoices):
        EASY = "facile", "Facile"
        MEDIUM = "moyen", "Moyen"
        HARD = "difficile", "Difficile"

    title = models.CharField("titre", max_length=80)
    description = models.TextField(blank=True)
    tip = models.CharField("astuce", max_length=200, blank=True)
    icon = models.CharField("icône (nom Lucide)", max_length=40, default="Leaf")
    category = models.ForeignKey(Category, on_delete=models.CASCADE, related_name="activities")
    points = models.PositiveIntegerField(default=10)
    co2_saved = models.DecimalField("CO₂ évité (kg)", max_digits=6, decimal_places=2, default=0)
    difficulty = models.CharField(max_length=10, choices=Difficulty.choices, default=Difficulty.EASY)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["category__order", "points"]
        verbose_name = "activité"

    def __str__(self):
        return self.title


class Completion(models.Model):
    """Un clic sur un « beau bouton » : une action réalisée."""

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="completions")
    activity = models.ForeignKey(Activity, on_delete=models.CASCADE, related_name="completions")
    points = models.PositiveIntegerField()
    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "action réalisée"

    def __str__(self):
        return f"{self.user} → {self.activity}"


class Badge(models.Model):
    class Rule(models.TextChoices):
        POINTS = "points", "Points cumulés"
        ACTIONS = "actions", "Nombre d'actions"
        STREAK = "streak", "Jours consécutifs"
        CATEGORY = "category", "Actions dans une catégorie"

    name = models.CharField("nom", max_length=60)
    description = models.CharField(max_length=200)
    icon = models.CharField(max_length=40, default="Award")
    color = models.CharField(max_length=9, default="#f59e0b")
    rule = models.CharField(max_length=10, choices=Rule.choices, default=Rule.POINTS)
    threshold = models.PositiveIntegerField("seuil", default=100)
    category = models.ForeignKey(Category, null=True, blank=True, on_delete=models.SET_NULL)

    class Meta:
        ordering = ["rule", "threshold"]

    def __str__(self):
        return self.name


class Profile(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="profile")
    avatar_icon = models.CharField(max_length=40, default="Sprout")
    avatar_color = models.CharField(max_length=9, default="#22c55e")
    points = models.PositiveIntegerField(default=0)

    def __str__(self):
        return f"Profil de {self.user}"

    # --- Niveaux -------------------------------------------------------
    @property
    def level_info(self):
        current = LEVELS[0]
        nxt = None
        for i, lvl in enumerate(LEVELS):
            if self.points >= lvl[0]:
                current = lvl
                nxt = LEVELS[i + 1] if i + 1 < len(LEVELS) else None
        index = LEVELS.index(current) + 1
        if nxt:
            span = nxt[0] - current[0]
            progress = round((self.points - current[0]) * 100 / span)
        else:
            progress = 100
        return {
            "number": index,
            "name": current[1],
            "icon": current[2],
            "progress": progress,
            "next_name": nxt[1] if nxt else None,
            "next_at": nxt[0] if nxt else None,
        }

    # --- Statistiques --------------------------------------------------
    @property
    def streak(self):
        """Nombre de jours consécutifs (jusqu'à aujourd'hui ou hier) avec au moins une action."""
        days = set(
            self.user.completions.dates("created_at", "day")
        )
        today = timezone.localdate()
        day = today if today in days else today - timedelta(days=1)
        count = 0
        while day in days:
            count += 1
            day -= timedelta(days=1)
        return count

    @property
    def co2_saved(self):
        total = self.user.completions.aggregate(t=models.Sum("activity__co2_saved"))["t"]
        return float(total or 0)


@receiver(post_save, sender=settings.AUTH_USER_MODEL)
def create_profile(sender, instance, created, **kwargs):
    if created:
        Profile.objects.get_or_create(user=instance)
