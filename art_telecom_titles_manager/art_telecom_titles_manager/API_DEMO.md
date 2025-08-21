# 🚀 Démonstration de l'API ART Telecom

## 📡 Test de l'API

### 1. Authentification

#### Connexion
```bash
curl -X POST http://localhost:8000/api/auth/login/ \
  -H "Content-Type: application/json" \
  -d '{"username":"admin","password":"admin123"}'
```

**Réponse attendue :**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "user": {
    "id": 1,
    "username": "admin",
    "role": "admin",
    "role_display": "Administrateur"
  }
}
```

#### Rafraîchissement du token
```bash
curl -X POST http://localhost:8000/api/auth/refresh/ \
  -H "Content-Type: application/json" \
  -d '{"refresh_token":"VOTRE_REFRESH_TOKEN"}'
```

### 2. Gestion des Demandes

#### Lister toutes les demandes (Admin/Personnel)
```bash
curl -H "Authorization: Bearer VOTRE_ACCESS_TOKEN" \
  http://localhost:8000/api/title-requests/
```

#### Créer une nouvelle demande
```bash
curl -X POST http://localhost:8000/api/title-requests/ \
  -H "Authorization: Bearer VOTRE_ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Demande de licence 4G",
    "description": "Demande de licence pour réseau 4G LTE",
    "operator": 1,
    "service_type": 1,
    "region": "Douala",
    "frequency_range": "1800-1900 MHz",
    "priority": "haute"
  }'
```

#### Valider une demande
```bash
curl -X POST http://localhost:8000/api/title-requests/1/validate/ \
  -H "Authorization: Bearer VOTRE_ACCESS_TOKEN"
```

#### Refuser une demande
```bash
curl -X POST http://localhost:8000/api/title-requests/1/reject/ \
  -H "Authorization: Bearer VOTRE_ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"rejection_reason": "Documents incomplets"}'
```

#### Ajouter un commentaire
```bash
curl -X POST http://localhost:8000/api/title-requests/1/add-comment/ \
  -H "Authorization: Bearer VOTRE_ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "content": "Demande en cours d\'examen",
    "is_internal": true
  }'
```

### 3. Gestion des Utilisateurs

#### Lister tous les utilisateurs (Admin uniquement)
```bash
curl -H "Authorization: Bearer VOTRE_ACCESS_TOKEN" \
  http://localhost:8000/api/users/
```

#### Créer un nouvel utilisateur (Admin uniquement)
```bash
curl -X POST http://localhost:8000/api/users/ \
  -H "Authorization: Bearer VOTRE_ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "username": "nouveau_user",
    "password": "motdepasse123",
    "password_confirm": "motdepasse123",
    "email": "nouveau@example.com",
    "first_name": "Nouveau",
    "last_name": "Utilisateur",
    "role": "utilisateur"
  }'
```

#### Profil utilisateur connecté
```bash
curl -H "Authorization: Bearer VOTRE_ACCESS_TOKEN" \
  http://localhost:8000/api/users/profile/
```

### 4. Gestion des Titres

#### Lister tous les titres
```bash
curl -H "Authorization: Bearer VOTRE_ACCESS_TOKEN" \
  http://localhost:8000/api/titles/
```

#### Créer un nouveau titre
```bash
curl -X POST http://localhost:8000/api/titles/ \
  -H "Authorization: Bearer VOTRE_ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "operator": 1,
    "service_type": 1,
    "title_number": "TIT-2024-0001",
    "frequency_range": "1800-1900 MHz",
    "region": "Douala",
    "issue_date": "2024-01-15",
    "expiry_date": "2025-01-15",
    "status": "actif",
    "revenue": "1000000.00"
  }'
```

### 5. Statistiques

#### Tableau de bord
```bash
curl -H "Authorization: Bearer VOTRE_ACCESS_TOKEN" \
  http://localhost:8000/api/statistics/dashboard/
```

#### Statistiques des demandes
```bash
curl -H "Authorization: Bearer VOTRE_ACCESS_TOKEN" \
  http://localhost:8000/api/title-requests/statistics/
```

### 6. Gestion des Documents

#### Lister les documents d'une demande
```bash
curl -H "Authorization: Bearer VOTRE_ACCESS_TOKEN" \
  http://localhost:8000/api/request-documents/?title_request=1
```

#### Créer un document (avec fichier)
```bash
curl -X POST http://localhost:8000/api/request-documents/ \
  -H "Authorization: Bearer VOTRE_ACCESS_TOKEN" \
  -F "title_request=1" \
  -F "document_type=cni" \
  -F "file=@/chemin/vers/fichier.pdf" \
  -F "description=Document d'identité"
```

### 7. Filtres et Recherche

#### Filtrer les demandes par statut
```bash
curl -H "Authorization: Bearer VOTRE_ACCESS_TOKEN" \
  "http://localhost:8000/api/title-requests/?status=en_attente"
```

#### Rechercher dans les demandes
```bash
curl -H "Authorization: Bearer VOTRE_ACCESS_TOKEN" \
  "http://localhost:8000/api/title-requests/?search=4G"
```

#### Trier les demandes
```bash
curl -H "Authorization: Bearer VOTRE_ACCESS_TOKEN" \
  "http://localhost:8000/api/title-requests/?ordering=-submission_date"
```

### 8. Pagination

#### Demander une page spécifique
```bash
curl -H "Authorization: Bearer VOTRE_ACCESS_TOKEN" \
  "http://localhost:8000/api/title-requests/?page=2&page_size=10"
```

## 🔐 Gestion des Permissions

### Rôles et Accès

| Endpoint | Admin | Personnel | Opérateur | Utilisateur |
|----------|-------|-----------|-----------|-------------|
| `/api/users/` | ✅ CRUD | ❌ | ❌ | ❌ |
| `/api/title-requests/` | ✅ CRUD | ✅ CRUD | ✅ R (own) | ✅ R (own) |
| `/api/titles/` | ✅ CRUD | ✅ R | ✅ R | ✅ R |
| `/api/statistics/` | ✅ | ✅ | ❌ | ❌ |

### Codes de Réponse

- **200** : Succès
- **201** : Créé avec succès
- **400** : Erreur de validation
- **401** : Non authentifié
- **403** : Accès interdit
- **404** : Ressource non trouvée
- **500** : Erreur serveur

## 📱 Test avec JavaScript

### Exemple de connexion
```javascript
const loginData = {
    username: 'admin',
    password: 'admin123'
};

fetch('http://localhost:8000/api/auth/login/', {
    method: 'POST',
    headers: {
        'Content-Type': 'application/json'
    },
    body: JSON.stringify(loginData)
})
.then(response => response.json())
.then(data => {
    console.log('Token:', data.access_token);
    localStorage.setItem('access_token', data.access_token);
})
.catch(error => console.error('Erreur:', error));
```

### Exemple de requête authentifiée
```javascript
const token = localStorage.getItem('access_token');

fetch('http://localhost:8000/api/title-requests/', {
    headers: {
        'Authorization': `Bearer ${token}`
    }
})
.then(response => response.json())
.then(data => {
    console.log('Demandes:', data.results);
})
.catch(error => console.error('Erreur:', error));
```

## 🧪 Test avec Postman

1. **Collection** : Importez cette collection dans Postman
2. **Variables** : Créez une variable `base_url` avec la valeur `http://localhost:8000/api`
3. **Tests** : Ajoutez des tests automatiques pour vérifier les réponses

### Variables d'environnement Postman
```json
{
  "base_url": "http://localhost:8000/api",
  "admin_token": "",
  "personnel_token": "",
  "operateur_token": "",
  "user_token": ""
}
```

## 🚨 Dépannage

### Erreurs courantes

#### 401 Unauthorized
- Vérifiez que le token JWT est valide
- Vérifiez que le token n'a pas expiré
- Utilisez le refresh token si nécessaire

#### 403 Forbidden
- Vérifiez que l'utilisateur a le bon rôle
- Vérifiez les permissions sur l'endpoint

#### 400 Bad Request
- Vérifiez la structure des données envoyées
- Vérifiez les champs requis
- Vérifiez les validations des modèles

### Logs Django
```bash
# Voir les logs en temps réel
tail -f backend_django/logs/django.log

# Voir les erreurs
grep "ERROR" backend_django/logs/django.log
```

## 📚 Documentation Complète

- **DRF Browsable API** : `http://localhost:8000/api/` (avec navigateur)
- **Admin Django** : `http://localhost:8000/admin/`
- **Code source** : Voir les fichiers `views.py`, `serializers.py`, `models.py`

---

**🎯 Objectif** : Tester et valider toutes les fonctionnalités de l'API avant la mise en production.