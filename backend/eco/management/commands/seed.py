"""Remplit la base avec les catégories, activités, badges et un compte de démo.

Usage : python manage.py seed
"""
import random
from datetime import timedelta

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand
from django.utils import timezone

from eco.models import Activity, Badge, Category, Completion

CATEGORIES = [
    # slug, nom, icône, couleur
    ("mobilite", "Mobilité douce", "Bike", "#06b6d4"),
    ("dechets", "Zéro déchet", "Recycle", "#22c55e"),
    ("energie", "Énergie", "Zap", "#f59e0b"),
    ("eau", "Eau", "Droplets", "#3b82f6"),
    ("alimentation", "Alimentation", "Salad", "#84cc16"),
    ("nature", "Nature & biodiversité", "TreePine", "#10b981"),
    ("partage", "Partage & entraide", "HeartHandshake", "#ec4899"),
]

ACTIVITIES = {
    "mobilite": [
        ("J'ai pris le vélo", "Bike", 20, 1.2, "facile", "Un trajet de 5 km à vélo évite environ 1 kg de CO₂."),
        ("Je suis venu·e à pied", "Footprints", 15, 0.8, "facile", "Marcher 30 min par jour, c'est bon pour toi et pour l'air."),
        ("Bus, tram ou métro", "Bus", 15, 1.0, "facile", "Les transports en commun émettent bien moins par passager."),
        ("Covoiturage", "Car", 20, 1.5, "moyen", "Une voiture pleine divise l'empreinte par le nombre de passagers."),
    ],
    "dechets": [
        ("Gourde au lieu de bouteille", "GlassWater", 10, 0.1, "facile", "Une gourde remplace des centaines de bouteilles par an."),
        ("Tri sélectif fait", "Recycle", 10, 0.3, "facile", "Bien trier, c'est donner une seconde vie aux matériaux."),
        ("Courses en vrac / sac réutilisable", "ShoppingBag", 15, 0.4, "facile", "Moins d'emballages, moins de déchets."),
        ("Compost des épluchures", "Sprout", 20, 0.5, "moyen", "Un tiers de nos poubelles peut être composté."),
        ("J'ai réparé au lieu de jeter", "Wrench", 30, 2.0, "difficile", "Réparer prolonge la vie des objets et évite d'en produire."),
    ],
    "energie": [
        ("Lumières éteintes", "Lightbulb", 5, 0.1, "facile", "Éteindre en quittant une pièce, le réflexe le plus simple."),
        ("Appareils débranchés", "Plug", 10, 0.2, "facile", "Les veilles représentent jusqu'à 10 % de la facture."),
        ("Chauffage baissé d'1 °C", "Thermometer", 15, 0.7, "moyen", "1 °C en moins, c'est environ 7 % d'énergie économisée."),
        ("Linge séché à l'air libre", "Wind", 15, 1.0, "facile", "Le sèche-linge est l'un des appareils les plus gourmands."),
    ],
    "eau": [
        ("Douche de moins de 5 min", "ShowerHead", 15, 0.3, "moyen", "Une douche courte économise jusqu'à 60 litres d'eau."),
        ("Robinet fermé en me brossant les dents", "Droplet", 5, 0.05, "facile", "Jusqu'à 12 litres économisés à chaque brossage."),
        ("Eau de pluie récupérée", "CloudRain", 20, 0.1, "moyen", "Parfait pour arroser les plantes."),
    ],
    "alimentation": [
        ("Repas végétarien", "Salad", 20, 1.5, "facile", "Un repas sans viande évite environ 1,5 kg de CO₂."),
        ("Fruits & légumes de saison", "Apple", 10, 0.4, "facile", "De saison et local, c'est meilleur et moins de transport."),
        ("Zéro gaspillage alimentaire", "UtensilsCrossed", 15, 0.6, "moyen", "Cuisiner les restes, c'est malin et délicieux."),
        ("Produits locaux achetés", "Store", 15, 0.5, "facile", "Soutenir les producteurs près de chez toi."),
    ],
    "nature": [
        ("Déchets ramassés dehors", "Trash2", 30, 0.2, "moyen", "Chaque déchet ramassé ne finira pas dans la mer."),
        ("Arbre ou plante planté·e", "TreeDeciduous", 40, 5.0, "difficile", "Un arbre absorbe jusqu'à 25 kg de CO₂ par an."),
        ("Coin pour les abeilles", "Flower2", 25, 0.1, "moyen", "Des fleurs mellifères aident les pollinisateurs."),
        ("Nichoir ou point d'eau pour oiseaux", "Bird", 25, 0.0, "moyen", "Un petit geste pour la biodiversité du quartier."),
    ],
    "partage": [
        ("Objet donné ou prêté", "Gift", 20, 1.0, "facile", "Donner, c'est éviter qu'un objet neuf soit fabriqué."),
        ("Vêtement de seconde main", "Shirt", 25, 3.0, "moyen", "Un t-shirt neuf demande 2 700 litres d'eau."),
        ("J'ai sensibilisé quelqu'un", "Megaphone", 15, 0.0, "facile", "L'exemple est contagieux : partage tes beaux boutons !"),
    ],
}

BADGES = [
    # nom, description, icône, couleur, règle, seuil, catégorie
    ("Premier pas", "Réaliser ta toute première action", "Footprints", "#22c55e", "actions", 1, None),
    ("Bien lancé·e", "10 actions réalisées", "Rocket", "#06b6d4", "actions", 10, None),
    ("Infatigable", "50 actions réalisées", "Medal", "#8b5cf6", "actions", 50, None),
    ("Centurion vert", "100 points cumulés", "Star", "#f59e0b", "points", 100, None),
    ("Super-héros éco", "500 points cumulés", "Shield", "#ef4444", "points", 500, None),
    ("Légende de la planète", "1500 points cumulés", "Crown", "#eab308", "points", 1500, None),
    ("En feu", "3 jours d'affilée", "Flame", "#f97316", "streak", 3, None),
    ("Semaine parfaite", "7 jours d'affilée", "CalendarCheck", "#14b8a6", "streak", 7, None),
    ("Roue libre", "10 actions mobilité douce", "Bike", "#06b6d4", "category", 10, "mobilite"),
    ("Roi du tri", "10 actions zéro déchet", "Recycle", "#22c55e", "category", 10, "dechets"),
    ("Goutte d'or", "10 actions pour l'eau", "Droplets", "#3b82f6", "category", 10, "eau"),
    ("Main verte", "5 actions nature", "TreePine", "#10b981", "category", 5, "nature"),
]

DEMO_FRIENDS = [
    ("lea", "Léa", "Flower2", "#ec4899"),
    ("malik", "Malik", "Bike", "#06b6d4"),
    ("ines", "Inès", "Sun", "#f59e0b"),
    ("tom", "Tom", "Leaf", "#22c55e"),
    ("sara", "Sara", "Waves", "#3b82f6"),
]


class Command(BaseCommand):
    help = "Crée les données de départ (activités, badges, comptes de démo)."

    def handle(self, *args, **options):
        cats = {}
        for order, (slug, name, icon, color) in enumerate(CATEGORIES):
            cats[slug], _ = Category.objects.update_or_create(
                slug=slug, defaults={"name": name, "icon": icon, "color": color, "order": order}
            )

        for slug, items in ACTIVITIES.items():
            for title, icon, pts, co2, diff, tip in items:
                Activity.objects.update_or_create(
                    title=title,
                    defaults={
                        "category": cats[slug], "icon": icon, "points": pts,
                        "co2_saved": co2, "difficulty": diff, "tip": tip,
                        "description": tip,
                    },
                )

        for name, desc, icon, color, rule, threshold, cat in BADGES:
            Badge.objects.update_or_create(
                name=name,
                defaults={
                    "description": desc, "icon": icon, "color": color, "rule": rule,
                    "threshold": threshold, "category": cats.get(cat) if cat else None,
                },
            )

        User = get_user_model()
        if not User.objects.filter(username="demo").exists():
            User.objects.create_user("demo", password="demo1234", first_name="Camille")
            self.stdout.write("Compte de démo : demo / demo1234")

        activities = list(Activity.objects.all())
        for username, first, icon, color in DEMO_FRIENDS:
            user, created = User.objects.get_or_create(username=username, defaults={"first_name": first})
            if not created:
                continue
            user.set_unusable_password()
            user.save()
            profile = user.profile
            profile.avatar_icon, profile.avatar_color = icon, color
            total = 0
            for _ in range(random.randint(8, 30)):
                act = random.choice(activities)
                when = timezone.now() - timedelta(days=random.randint(0, 20), hours=random.randint(0, 12))
                Completion.objects.create(user=user, activity=act, points=act.points, created_at=when)
                total += act.points
            profile.points = total
            profile.save()

        self.stdout.write(self.style.SUCCESS("Données créées : les beaux boutons sont prêts ! 🌱"))
