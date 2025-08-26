from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from core.models import UserProfile, Offer, Application, Rating
from datetime import date, timedelta
import random

User = get_user_model()

class Command(BaseCommand):
    help = 'Create sample data for E-Connect'

    def handle(self, *args, **options):
        self.stdout.write('Creating sample data...')

        # Create actors
        actors_data = [
            {
                'email': 'acteur1@example.com',
                'username': 'acteur1',
                'first_name': 'Jean',
                'last_name': 'Dupont',
                'is_actor': True,
                'organisation': 'TechCorp SARL',
                'secteur': 'Technologie',
                'localisation': 'Dakar, Sénégal',
                'bio': 'Entrepreneur expérimenté dans le domaine technologique avec 10 ans d\'expérience.'
            },
            {
                'email': 'acteur2@example.com',
                'username': 'acteur2',
                'first_name': 'Marie',
                'last_name': 'Martin',
                'is_actor': True,
                'organisation': 'FinanceAfrica',
                'secteur': 'Finance',
                'localisation': 'Abidjan, Côte d\'Ivoire',
                'bio': 'Spécialiste en finance et investissement pour les startups africaines.'
            },
            {
                'email': 'acteur3@example.com',
                'username': 'acteur3',
                'first_name': 'Amadou',
                'last_name': 'Ba',
                'is_actor': True,
                'organisation': 'AgriInnovate',
                'secteur': 'Agriculture',
                'localisation': 'Bamako, Mali',
                'bio': 'Innovateur dans l\'agriculture moderne et les technologies vertes.'
            }
        ]

        # Create entrepreneurs
        entrepreneurs_data = [
            {
                'email': 'entrepreneur1@example.com',
                'username': 'entrepreneur1',
                'first_name': 'Fatou',
                'last_name': 'Diop',
                'is_entrepreneur': True,
                'organisation': 'EduTech Solutions',
                'secteur': 'Éducation',
                'localisation': 'Dakar, Sénégal',
                'bio': 'Développeuse passionnée par l\'éducation numérique en Afrique.'
            },
            {
                'email': 'entrepreneur2@example.com',
                'username': 'entrepreneur2',
                'first_name': 'Kofi',
                'last_name': 'Asante',
                'is_entrepreneur': True,
                'organisation': 'HealthConnect',
                'secteur': 'Santé',
                'localisation': 'Accra, Ghana',
                'bio': 'Entrepreneur social dans le domaine de la santé digitale.'
            },
            {
                'email': 'entrepreneur3@example.com',
                'username': 'entrepreneur3',
                'first_name': 'Aisha',
                'last_name': 'Kone',
                'is_entrepreneur': True,
                'organisation': 'GreenEnergy Mali',
                'secteur': 'Énergie',
                'localisation': 'Bamako, Mali',
                'bio': 'Spécialiste en énergies renouvelables et solutions durables.'
            }
        ]

        # Create users and profiles
        actors = []
        entrepreneurs = []

        for actor_data in actors_data:
            user, created = User.objects.get_or_create(
                email=actor_data['email'],
                defaults={
                    'username': actor_data['username'],
                    'first_name': actor_data['first_name'],
                    'last_name': actor_data['last_name'],
                    'is_actor': actor_data['is_actor'],
                }
            )
            if created:
                user.set_password('password123')
                user.save()
                
                UserProfile.objects.get_or_create(
                    user=user,
                    defaults={
                        'organisation': actor_data['organisation'],
                        'secteur': actor_data['secteur'],
                        'localisation': actor_data['localisation'],
                        'bio': actor_data['bio'],
                    }
                )
                actors.append(user)
                self.stdout.write(f'Created actor: {user.email}')

        for entrepreneur_data in entrepreneurs_data:
            user, created = User.objects.get_or_create(
                email=entrepreneur_data['email'],
                defaults={
                    'username': entrepreneur_data['username'],
                    'first_name': entrepreneur_data['first_name'],
                    'last_name': entrepreneur_data['last_name'],
                    'is_entrepreneur': entrepreneur_data['is_entrepreneur'],
                }
            )
            if created:
                user.set_password('password123')
                user.save()
                
                UserProfile.objects.get_or_create(
                    user=user,
                    defaults={
                        'organisation': entrepreneur_data['organisation'],
                        'secteur': entrepreneur_data['secteur'],
                        'localisation': entrepreneur_data['localisation'],
                        'bio': entrepreneur_data['bio'],
                    }
                )
                entrepreneurs.append(user)
                self.stdout.write(f'Created entrepreneur: {user.email}')

        # Create offers
        offers_data = [
            {
                'titre': 'Financement pour application mobile éducative',
                'description': 'Recherche d\'un développeur talentueux pour créer une application mobile révolutionnaire dans le domaine de l\'éducation. L\'application vise à démocratiser l\'accès à l\'éducation de qualité en Afrique de l\'Ouest.',
                'type_offre': 'cash',
                'value_cfa': 2500000,
                'contreparties': 'Développement complet de l\'application, formation de l\'équipe, support technique pendant 6 mois',
                'conditions': 'Expérience minimum 3 ans en développement mobile, portfolio démontrable, disponibilité immédiate',
                'lieux_possibles': 'Dakar, Sénégal ou télétravail',
                'date_disponibilite': date.today() + timedelta(days=7),
                'statut': 'published'
            },
            {
                'titre': 'Partenariat stratégique en microfinance',
                'description': 'Opportunité unique de partenariat pour développer des solutions de microfinance innovantes. Nous cherchons un entrepreneur visionnaire pour révolutionner l\'accès au crédit pour les PME africaines.',
                'type_offre': 'equity',
                'value_cfa': 5000000,
                'contreparties': '20% d\'equity dans la société, participation au conseil d\'administration, revenus partagés',
                'conditions': 'Expérience en finance, réseau professionnel établi, engagement à long terme',
                'lieux_possibles': 'Abidjan, Côte d\'Ivoire',
                'date_disponibilite': date.today() + timedelta(days=14),
                'statut': 'published'
            },
            {
                'titre': 'Développement de solutions AgriTech',
                'description': 'Projet ambitieux de modernisation de l\'agriculture malienne par la technologie. Recherche d\'un partenaire technique pour développer des outils d\'aide à la décision pour les agriculteurs.',
                'type_offre': 'service',
                'value_cfa': 1800000,
                'contreparties': 'Développement de plateforme web et mobile, formation des utilisateurs, maintenance',
                'conditions': 'Connaissance du secteur agricole, compétences en IoT et data analytics',
                'lieux_possibles': 'Bamako, Mali',
                'date_disponibilite': date.today() + timedelta(days=21),
                'statut': 'published'
            },
            {
                'titre': 'Plateforme de télémédecine pour l\'Afrique',
                'description': 'Initiative révolutionnaire pour améliorer l\'accès aux soins de santé dans les zones rurales africaines. Recherche d\'un développeur expérimenté pour créer une plateforme de télémédecine complète.',
                'type_offre': 'revshare',
                'value_cfa': 3200000,
                'contreparties': '30% des revenus générés, participation aux décisions stratégiques',
                'conditions': 'Expérience en développement web, connaissance du secteur santé, certification sécurité',
                'lieux_possibles': 'Accra, Ghana ou télétravail',
                'date_disponibilite': date.today() + timedelta(days=10),
                'statut': 'published'
            },
            {
                'titre': 'Système de gestion énergétique intelligent',
                'description': 'Développement d\'un système intelligent de gestion de l\'énergie solaire pour les communautés rurales. Projet d\'impact social majeur avec potentiel de scalabilité continental.',
                'type_offre': 'material',
                'value_cfa': 2800000,
                'contreparties': 'Équipements techniques, formation spécialisée, support logistique',
                'conditions': 'Ingénieur en énergie renouvelable, expérience terrain, mobilité géographique',
                'lieux_possibles': 'Bamako, Mali',
                'date_disponibilite': date.today() + timedelta(days=30),
                'statut': 'published'
            },
            {
                'titre': 'Application de commerce électronique B2B',
                'description': 'Création d\'une plateforme de commerce électronique spécialisée dans les échanges B2B entre entreprises africaines. Vision de créer l\'Amazon africain pour les professionnels.',
                'type_offre': 'cash',
                'value_cfa': 4500000,
                'contreparties': 'Développement complet, stratégie marketing, accompagnement business',
                'conditions': 'Expérience e-commerce, compétences full-stack, vision entrepreneuriale',
                'lieux_possibles': 'Dakar, Sénégal',
                'date_disponibilite': date.today() + timedelta(days=5),
                'statut': 'published'
            }
        ]

        created_offers = []
        for i, offer_data in enumerate(offers_data):
            actor = actors[i % len(actors)]  # Distribute offers among actors
            offer, created = Offer.objects.get_or_create(
                titre=offer_data['titre'],
                actor=actor,
                defaults=offer_data
            )
            if created:
                created_offers.append(offer)
                self.stdout.write(f'Created offer: {offer.titre}')

        # Create applications
        applications_data = [
            {
                'pitch': 'Bonjour, je suis développeuse mobile avec 5 ans d\'expérience dans le développement d\'applications éducatives. J\'ai déjà créé 3 applications qui ont été téléchargées plus de 100k fois. Mon expertise en React Native et mon expérience dans le secteur éducatif africain font de moi la candidate idéale pour ce projet. Je suis passionnée par l\'impact social de la technologie.',
                'statut': 'accepted'
            },
            {
                'pitch': 'En tant qu\'entrepreneur dans le secteur de la santé digitale, je comprends parfaitement les défis de l\'accès aux soins en Afrique. Mon expérience avec HealthConnect m\'a permis de développer une expertise unique en télémédecine. Je propose une approche innovante combinant IA et interface utilisateur intuitive pour maximiser l\'adoption par les communautés rurales.',
                'statut': 'submitted'
            },
            {
                'pitch': 'Spécialiste en énergies renouvelables avec 7 ans d\'expérience terrain en Afrique de l\'Ouest. J\'ai dirigé l\'installation de plus de 50 systèmes solaires communautaires. Ma connaissance approfondie des défis énergétiques ruraux et mon réseau de partenaires locaux garantissent le succès de ce projet d\'impact.',
                'statut': 'under_review'
            },
            {
                'pitch': 'Développeur full-stack passionné par l\'e-commerce et l\'entrepreneuriat africain. J\'ai contribué au développement de 2 plateformes e-commerce qui génèrent aujourd\'hui plus de 500M FCFA de chiffre d\'affaires annuel. Ma vision : créer l\'écosystème digital qui permettra aux entreprises africaines de prospérer dans l\'économie mondiale.',
                'statut': 'accepted'
            }
        ]

        # Create applications with some variety
        for i, app_data in enumerate(applications_data):
            if i < len(created_offers) and i < len(entrepreneurs):
                offer = created_offers[i]
                entrepreneur = entrepreneurs[i % len(entrepreneurs)]
                
                application, created = Application.objects.get_or_create(
                    offer=offer,
                    entrepreneur=entrepreneur,
                    defaults={
                        'pitch': app_data['pitch'],
                        'statut': app_data['statut']
                    }
                )
                if created:
                    self.stdout.write(f'Created application for offer: {offer.titre}')

        # Create some ratings
        ratings_data = [
            {'score': 5, 'commentaire': 'Collaboration exceptionnelle ! Communication parfaite, délais respectés et qualité de travail remarquable. Je recommande vivement.'},
            {'score': 4, 'commentaire': 'Très bonne expérience. Professionnel et compétent. Quelques petits ajustements sur la communication mais résultat final excellent.'},
            {'score': 5, 'commentaire': 'Partenaire idéal ! Vision partagée, expertise technique solide et engagement total dans le projet. Hâte de retravailler ensemble.'},
        ]

        # Add ratings to accepted applications
        accepted_applications = Application.objects.filter(statut='accepted')
        for i, app in enumerate(accepted_applications[:3]):
            if i < len(ratings_data):
                rating_data = ratings_data[i]
                # Actor rates entrepreneur
                Rating.objects.get_or_create(
                    application=app,
                    auteur=app.offer.actor,
                    cible=app.entrepreneur,
                    defaults=rating_data
                )
                # Entrepreneur rates actor
                entrepreneur_rating = {
                    'score': rating_data['score'],
                    'commentaire': f"Excellent acteur ! {rating_data['commentaire']}"
                }
                Rating.objects.get_or_create(
                    application=app,
                    auteur=app.entrepreneur,
                    cible=app.offer.actor,
                    defaults=entrepreneur_rating
                )
                self.stdout.write(f'Created ratings for application: {app.pk}')

        self.stdout.write(
            self.style.SUCCESS(
                f'Successfully created sample data:\n'
                f'- {len(actors)} actors\n'
                f'- {len(entrepreneurs)} entrepreneurs\n'
                f'- {len(created_offers)} offers\n'
                f'- {Application.objects.count()} applications\n'
                f'- {Rating.objects.count()} ratings\n\n'
                f'Login credentials:\n'
                f'All users: password123\n'
                f'Actors: acteur1@example.com, acteur2@example.com, acteur3@example.com\n'
                f'Entrepreneurs: entrepreneur1@example.com, entrepreneur2@example.com, entrepreneur3@example.com'
            )
        )
