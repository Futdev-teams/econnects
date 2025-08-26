# E-Connect - Plateforme de Mise en Relation Acteurs-Entrepreneurs

E-Connect est une plateforme web moderne qui facilite la mise en relation entre acteurs (investisseurs, incubateurs, etc.) et entrepreneurs pour créer des partenariats durables et fructueux.

## Fonctionnalités

### Pour les Acteurs
- Création et gestion d'offres (Cash, Service, Matériel, Equity, Revenue Share)
- Suivi des candidatures reçues
- Planification de rendez-vous avec QR codes
- Validation des accords et finalisation
- Système de notation et évaluation
- Dashboard avec statistiques en temps réel
- Export des données (CSV, PDF)

### Pour les Entrepreneurs
- Recherche et filtrage d'offres
- Candidature avec pitch et documents
- Suivi du statut des candidatures
- Confirmation de rendez-vous
- Évaluation des acteurs
- Notifications en temps réel

### Fonctionnalités Générales
- Authentification sécurisée
- Interface multilingue (Français/Anglais)
- Mode sombre/clair
- Design responsive
- Notifications push
- Système de rating bidirectionnel

## Installation

### Prérequis
- Python 3.8+
- Django 4.2+
- SQLite (inclus avec Python)

### Installation rapide

1. **Cloner le projet**
\`\`\`bash
git clone <repository-url>
cd e-connect-django
\`\`\`

2. **Créer un environnement virtuel**
\`\`\`bash
python -m venv venv
source venv/bin/activate  # Linux/Mac
# ou
venv\Scripts\activate  # Windows
\`\`\`

3. **Installer les dépendances**
\`\`\`bash
pip install -r requirements.txt
\`\`\`

4. **Configurer la base de données**
\`\`\`bash
python manage.py makemigrations
python manage.py migrate
\`\`\`

5. **Créer un superutilisateur**
\`\`\`bash
python manage.py createsuperuser
\`\`\`

6. **Charger les données de test**
\`\`\`bash
python manage.py create_sample_data
\`\`\`

7. **Lancer le serveur**
\`\`\`bash
python manage.py runserver
\`\`\`

8. **Accéder à l'application**
- Application : http://127.0.0.1:8000/
- Admin : http://127.0.0.1:8000/admin/

## Données de Test

Après avoir exécuté `python manage.py create_sample_data`, vous aurez accès à :

### Comptes Acteurs
- **acteur1@example.com** (TechCorp Africa - Technologie)
- **acteur2@example.com** (Green Invest - Environnement)  
- **acteur3@example.com** (AgriFinance - Agriculture)

### Comptes Entrepreneurs
- **entrepreneur1@example.com** (EduTech Solutions)
- **entrepreneur2@example.com** (HealthCare Innovation)
- **entrepreneur3@example.com** (AgriTech Pro)
- **entrepreneur4@example.com** (FinTech Africa)

**Mot de passe pour tous les comptes : `password123`**

### Offres Pré-créées
- Financement Startup EdTech - 50M FCFA
- Partenariat Technologique HealthTech - 25M FCFA
- Équipements Agricoles - 75M FCFA
- Investissement Equity FinTech - 100M FCFA
- Revenue Share E-commerce - 30M FCFA

## Structure du Projet

\`\`\`
e-connect-django/
├── econnect/           # Configuration Django
├── core/               # Application principale
│   ├── models.py       # Modèles de données
│   ├── views.py        # Vues et logique métier
│   ├── forms.py        # Formulaires
│   ├── urls.py         # URLs
│   └── management/     # Commandes personnalisées
├── templates/          # Templates HTML
│   ├── base.html       # Template de base
│   └── pages/          # Pages de l'application
├── static/             # Fichiers statiques
├── media/              # Fichiers uploadés
└── locale/             # Fichiers de traduction
\`\`\`

## Logique Métier

### Gestion des Offres
- Les acteurs peuvent créer des offres en mode brouillon
- Une fois publiées, les offres sont visibles par tous les entrepreneurs
- Les offres avec candidatures ne peuvent plus être modifiées/supprimées
- Seul le statut peut être changé vers "finalisé"

### Processus de Candidature
1. L'entrepreneur soumet une candidature avec pitch
2. L'acteur examine et accepte/refuse
3. Si acceptée, planification d'un rendez-vous avec QR code
4. Validation de l'accord final
5. Évaluation mutuelle

### Système de Notation
- Notation de 1 à 5 étoiles
- Calcul automatique de la moyenne
- Impact sur la fiabilité des utilisateurs

## Technologies Utilisées

- **Backend** : Django 4.2, Python 3.8+
- **Frontend** : HTML5, Tailwind CSS, JavaScript
- **Base de données** : SQLite (développement)
- **Authentification** : Django Auth
- **Internationalisation** : Django i18n
- **Génération QR** : qrcode library
- **Charts** : Chart.js

## Déploiement

### Variables d'environnement
Créer un fichier `.env` :
\`\`\`
SECRET_KEY=your-secret-key
DEBUG=False
ALLOWED_HOSTS=your-domain.com
DATABASE_URL=your-database-url
EMAIL_HOST=your-smtp-host
EMAIL_PORT=587
EMAIL_HOST_USER=your-email
EMAIL_HOST_PASSWORD=your-password
\`\`\`

### Production
1. Configurer les variables d'environnement
2. Utiliser PostgreSQL en production
3. Configurer les fichiers statiques avec WhiteNoise
4. Utiliser un serveur WSGI (Gunicorn)
5. Configurer HTTPS

## Contribution

1. Fork le projet
2. Créer une branche feature (`git checkout -b feature/AmazingFeature`)
3. Commit les changements (`git commit -m 'Add AmazingFeature'`)
4. Push vers la branche (`git push origin feature/AmazingFeature`)
5. Ouvrir une Pull Request

## Support

Pour toute question ou problème :
- Créer une issue sur GitHub
- Contacter l'équipe de développement
- Consulter la documentation

## Licence

Ce projet est sous licence MIT. Voir le fichier `LICENSE` pour plus de détails.

---

**E-Connect** - Connectez vos ambitions 🚀
\`\`\`

Maintenant, créons les pages HTML manquantes pour compléter l'application :
