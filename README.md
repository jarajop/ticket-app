# 🎫 TicketApp Sénégal — FastAPI + Intech API

Application de vente de billets avec paiement Wave & Orange Money via **Intech API V2**.

## Stack
- **Backend** : FastAPI + Jinja2 + SQLite
- **Paiement** : Intech API V2 (Wave `WAVE_SN_API_CASH_IN`, Orange Money `ORANGE_SN_API_CASH_IN`)
- **Ticket** : PDF généré avec ReportLab + QR Code (qrcode)
- **Sécurité callback** : vérification SHA256

---

## 1. Prérequis Intech

1. Créer un compte développeur sur https://intech.sn
2. Générer une clé API depuis le tableau de bord
3. Activer les services **WAVE_SN_API_CASH_IN** et **ORANGE_SN_API_CASH_IN**
4. Renseigner votre URL de callback IPN : `https://VOTRE_DOMAINE/callback/intech`

> ⚠️ L'URL de callback **doit être en HTTPS** et accessible publiquement.
> En développement local, utiliser ngrok : `ngrok http 8000`

---

## 2. Installation

```bash
# Cloner / copier le projet
cd ticket_app

# Installer les dépendances
pip install -r requirements.txt

# Configurer l'environnement
cp .env.example .env
# Éditer .env avec votre clé API et votre URL de base
```

---

## 3. Configuration `.env`

```ini
INTECH_API_KEY=VOTRE_CLE_API_INTECH
APP_BASE_URL=https://votre-domaine.com   # ou http://xxx.ngrok.io en dev
TICKET_PRICE=5000
TICKET_EVENT=Mon Super Événement 2025
```

---

## 4. Lancer le serveur

```bash
cd ticket_app
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

Accès : http://localhost:8000

---

## 5. Flux complet

```
Utilisateur remplit le formulaire (nom, email, téléphone, mode de paiement)
     ↓
POST /checkout
     ↓
Backend appelle Intech API : POST /api-services/operation
  - codeService: WAVE_SN_API_CASH_IN ou ORANGE_SN_API_CASH_IN
  - apiKey dans le body (POST)
  - urlIpn: https://votre-domaine/callback/intech
     ↓
Intech renvoie une paymentUrl (Wave) ou déclenche USSD (Orange Money)
     ↓
Utilisateur confirme sur son téléphone
     ↓
Intech envoie callback POST /callback/intech avec status=SUCCESS
     ↓
Backend vérifie le hash SHA256, génère le PDF ticket + QR Code
     ↓
Utilisateur voit /status/{order_id} avec bouton "Télécharger mon billet"
```

---

## 6. Endpoints

| Route                    | Méthode | Description                              |
|--------------------------|---------|------------------------------------------|
| `/`                      | GET     | Formulaire d'achat                       |
| `/checkout`              | POST    | Crée commande + appelle Intech           |
| `/callback/intech`       | POST    | Webhook IPN Intech (SHA256 vérifié)      |
| `/status/{order_id}`     | GET     | Statut de la commande                    |
| `/download/{order_id}`   | GET     | Téléchargement du PDF ticket             |
| `/verify/{order_id}`     | GET     | Vérification QR code à l'entrée         |

---

## 7. Authentification Intech API (selon la doc officielle)

- **GET requests** : clé API dans le header `Secretkey: votre_cle`
- **POST requests** : clé API dans le body `{"apiKey": "votre_cle", ...}`

---

## 8. Codes de service utilisés

| Service        | codeService              |
|----------------|--------------------------|
| Wave CashIn    | `WAVE_SN_API_CASH_IN`    |
| Orange Money CashIn | `ORANGE_SN_API_CASH_IN` |

---

## 9. Sécurité callback SHA256

Intech envoie un hash dans le callback. La vérification se fait ainsi :

```python
raw      = apiKey + externalTransactionId + amount
expected = SHA256(raw).hexdigest()
```

⚠️ Si Intech ne documente pas exactement la formule du hash pour votre compte,
contactez le support Intech (WhatsApp: +221 77 245 71 99 ou Discord).

---

## 10. Production

- Utiliser un **vrai domaine HTTPS** (Let's Encrypt)
- Mettre `APP_BASE_URL` en HTTPS dans `.env`
- Utiliser **gunicorn** : `gunicorn main:app -w 4 -k uvicorn.workers.UvicornWorker`
- Remplacer SQLite par PostgreSQL pour la prod
