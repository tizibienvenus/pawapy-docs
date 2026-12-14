# Documentation pawaPay — Swagger UI & proxy local

Ce projet fournit une interface Swagger UI locale pour consulter et tester l’API Merchant pawaPay V2. Il inclut également un reverse proxy Flask limité à l’environnement sandbox afin d’éviter les restrictions CORS depuis le navigateur.

## Aperçu

Le projet expose trois éléments principaux :

- une documentation OpenAPI navigable sur `http://127.0.0.1:8080/` ;
- un proxy local sur `http://127.0.0.1:8080/pawapay` vers `https://api.sandbox.pawapay.io` ;
- un endpoint de santé sur `http://127.0.0.1:8080/health`.

## Architecture

```mermaid
flowchart LR
    Browser["Navigateur<br/>Swagger UI"]

    subgraph Local["Serveur local 127.0.0.1:8080"]
        Flask["Flask<br/>server.py"]
        Static["Ressources Swagger<br/>HTML, CSS et JavaScript"]
        OpenAPI["Documents OpenAPI<br/>JSON"]
    end

    Sandbox["API pawaPay Sandbox<br/>api.sandbox.pawapay.io"]

    Browser -->|"HTTP local GET /"| Flask
    Flask --> Static
    Flask --> OpenAPI
    Browser -->|"GET /pawapay/v2/..."| Flask
    Browser -->|"POST /pawapay/v2/..."| Flask
    Flask -->|"HTTPS + vérification TLS"| Sandbox
    Sandbox -->|"Réponse JSON"| Flask
    Flask -->|"Réponse CORS contrôlée"| Browser
```

Le serveur Flask sert les ressources Swagger locales, fournit les fichiers OpenAPI autorisés et transmet les requêtes de `/pawapay/...` vers le sandbox pawaPay.

### Flux d’une requête Swagger

```mermaid
sequenceDiagram
    actor Utilisateur
    participant Swagger as Swagger UI
    participant Proxy as Reverse proxy Flask
    participant PawaPay as API pawaPay Sandbox

    Utilisateur->>Swagger: Sélectionne une opération
    Utilisateur->>Swagger: Saisit le jeton Bearer
    Utilisateur->>Swagger: Envoie la requête
    Swagger->>Proxy: HTTP vers /pawapay/v2/... 
    Proxy->>Proxy: Valide le chemin
    Proxy->>Proxy: Filtre les en-têtes autorisés
    Proxy->>PawaPay: HTTPS avec corps et paramètres
    PawaPay-->>Proxy: Statut, en-têtes et corps
    Proxy->>Proxy: Supprime les en-têtes incompatibles
    Proxy-->>Swagger: Réponse proxifiée
    Swagger-->>Utilisateur: Affiche le résultat
```

## Fichiers du projet

| Fichier | Rôle |
|---|---|
| `server.py` | Serveur Flask, proxy HTTP, CORS et health check. |
| `execute.sh` | Crée l’environnement virtuel, installe Flask et Requests, puis lance le serveur. |
| `swagger-embed.html` | Page Swagger UI chargée à la racine du serveur. |
| `swagger-ui-bundle.js` | Bibliothèque JavaScript Swagger UI. |
| `swagger-ui-standalone-preset.js` | Présentation autonome Swagger UI. |
| `swagger-ui.css` | Feuille de styles locale de Swagger UI. |
| `pawaPay-openapi-detailed.json` | Spécification OpenAPI destinée à Swagger UI. Elle contient les serveurs sandbox et proxy. |
| `pawaPay-openapi-proxy.json` | Variante configurée uniquement pour utiliser le serveur proxy local `/pawapay`. |
| `favicon-32x32.png` | Icône de l’interface Swagger UI. |
| `.gitignore` | Exclut `.venv/` et le dossier `secrets/` du suivi Git. |

## Prérequis

- Linux ou environnement compatible avec Bash.
- Python 3.
- Accès réseau HTTPS vers `api.sandbox.pawapay.io`.
- Un jeton API pawaPay valide pour les appels authentifiés.

## Installation et lancement

Depuis le dossier du projet :

```bash
chmod +x execute.sh
./execute.sh
```

Le script :

1. se place dans le dossier du script ;
2. crée `.venv/` s’il n’existe pas ;
3. active l’environnement virtuel ;
4. installe `flask` et `requests` ;
5. lance `server.py` sur `127.0.0.1:8080`.

Pour lancer le serveur manuellement :

```bash
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install flask requests
python3 server.py
```

## URLs disponibles

| URL | Description |
|---|---|
| `http://127.0.0.1:8080/` | Swagger UI locale. |
| `http://127.0.0.1:8080/health` | Vérification de disponibilité du serveur. |
| `http://127.0.0.1:8080/pawapay/<endpoint>` | Proxy vers l’API pawaPay sandbox. |
| `http://127.0.0.1:8080/pawaPay-openapi-detailed.json` | Document OpenAPI détaillé. |
| `http://127.0.0.1:8080/pawaPay-openapi-proxy.json` | Document OpenAPI orienté proxy local. |

Exemple :

```bash
curl http://127.0.0.1:8080/health
curl -H "Authorization: Bearer <TOKEN>" \
  http://127.0.0.1:8080/pawapay/v2/wallet-balances
```

Ne stockez pas de jeton réel dans les fichiers, commandes partagées, captures ou dépôts Git.

## Utilisation dans Swagger UI

1. Ouvrir `http://127.0.0.1:8080/`.
2. Cliquer sur **Authorize**.
3. Saisir le jeton au format attendu par Swagger (`Bearer` est géré par le schéma HTTP bearer).
4. Sélectionner un endpoint.
5. Cliquer sur **Try it out**, renseigner les paramètres et envoyer la requête.

Swagger conserve l’autorisation dans le navigateur grâce à `persistAuthorization: true`. L’URL de validation distante est désactivée avec `validatorUrl: null`.

Dans `swagger-embed.html`, le fichier `pawaPay-openapi-detailed.json` est actuellement chargé. Ce fichier propose deux serveurs : l’API sandbox directe et le proxy local.

## Endpoints documentés

La spécification OpenAPI contient 27 opérations.

```mermaid
flowchart TB
    API(["pawaPay Merchant API V2"])

    API --> Deposits["Dépôts"]
    Deposits --> DepositCreate["POST /v2/deposits<br/>Initier un dépôt"]
    Deposits --> DepositStatus["GET /v2/deposits/{depositId}<br/>Consulter un dépôt"]
    Deposits --> DepositCallback["POST /v2/deposits/resend-callback/{depositId}<br/>Renvoyer un callback"]

    API --> Checkouts["Checkouts"]
    Checkouts --> CheckoutCreate["POST /v2/checkouts<br/>Initier un checkout"]
    Checkouts --> CheckoutStatus["GET /v2/checkouts/{checkoutId}<br/>Consulter un checkout"]
    Checkouts --> CheckoutExpire["POST /v2/checkouts/{checkoutId}/expire<br/>Expirer un checkout"]

    API --> Payouts["Payouts"]
    Payouts --> PayoutCreate["POST /v2/payouts<br/>Initier un payout"]
    Payouts --> PayoutBulk["POST /v2/payouts/bulk<br/>Payouts en masse"]
    Payouts --> PayoutStatus["GET /v2/payouts/{payoutId}<br/>Consulter un payout"]
    Payouts --> PayoutCallback["POST /v2/payouts/resend-callback/{payoutId}<br/>Renvoyer un callback"]
    Payouts --> PayoutCancel["POST /v2/payouts/fail-enqueued/{payoutId}<br/>Annuler un payout"]

    API --> Remittances["Remises"]
    Remittances --> RemittanceCreate["POST /v2/remittances<br/>Initier une remise"]
    Remittances --> RemittanceBulk["POST /v2/remittances/bulk<br/>Remises en masse"]
    Remittances --> RemittanceStatus["GET /v2/remittances/{remittanceId}<br/>Consulter une remise"]
    Remittances --> RemittanceCallback["POST /v2/remittances/resend-callback/{remittanceId}<br/>Renvoyer un callback"]
    Remittances --> RemittanceCancel["POST /v2/remittances/fail-enqueued/{remittanceId}<br/>Annuler une remise"]

    API --> Refunds["Remboursements"]
    Refunds --> RefundCreate["POST /v2/refunds<br/>Initier un remboursement"]
    Refunds --> RefundStatus["GET /v2/refunds/{refundId}<br/>Consulter un remboursement"]
    Refunds --> RefundCallback["POST /v2/refunds/resend-callback/{refundId}<br/>Renvoyer un callback"]

    API --> Utility["Paiement et configuration"]
    Utility --> PaymentPage["POST /v2/paymentpage<br/>Paiement par page"]
    Utility --> Wallet["GET /v2/wallet-balances<br/>Soldes des portefeuilles"]
    Utility --> StatementCreate["POST /v2/statements<br/>Initier un relevé"]
    Utility --> StatementStatus["GET /v2/statements/{statementId}<br/>Consulter un relevé"]
    Utility --> Availability["GET /v2/availability<br/>Disponibilité"]
    Utility --> ActiveConfig["GET /v2/active-conf<br/>Configuration active"]
    Utility --> Predict["POST /v2/predict-provider<br/>Prédire un fournisseur"]
    Utility --> PublicKey["GET /v2/public-key/http<br/>Clés publiques"]
```

### Détail des opérations

### Dépôts

- `POST /v2/deposits` — initier un dépôt.
- `GET /v2/deposits/{depositId}` — consulter un dépôt.
- `POST /v2/deposits/resend-callback/{depositId}` — renvoyer le callback d’un dépôt.

### Checkouts

- `POST /v2/checkouts` — initier un checkout.
- `GET /v2/checkouts/{checkoutId}` — consulter un checkout.
- `POST /v2/checkouts/{checkoutId}/expire` — expirer un checkout.

### Payouts

- `POST /v2/payouts` — initier un payout.
- `POST /v2/payouts/bulk` — initier plusieurs payouts.
- `GET /v2/payouts/{payoutId}` — consulter un payout.
- `POST /v2/payouts/resend-callback/{payoutId}` — renvoyer un callback.
- `POST /v2/payouts/fail-enqueued/{payoutId}` — annuler un payout en file d’attente.

### Remises

- `POST /v2/remittances` — initier une remise.
- `POST /v2/remittances/bulk` — initier plusieurs remises.
- `GET /v2/remittances/{remittanceId}` — consulter une remise.
- `POST /v2/remittances/resend-callback/{remittanceId}` — renvoyer un callback.
- `POST /v2/remittances/fail-enqueued/{remittanceId}` — annuler une remise en file d’attente.

### Remboursements

- `POST /v2/refunds` — initier un remboursement.
- `GET /v2/refunds/{refundId}` — consulter un remboursement.
- `POST /v2/refunds/resend-callback/{refundId}` — renvoyer un callback.

### Paiement, comptes et configuration

- `POST /v2/paymentpage` — créer un dépôt via la page de paiement.
- `GET /v2/wallet-balances` — consulter les soldes des portefeuilles.
- `POST /v2/statements` — initier une demande de relevé.
- `GET /v2/statements/{statementId}` — consulter un relevé.
- `GET /v2/availability` — consulter la disponibilité des fournisseurs.
- `GET /v2/active-conf` — consulter la configuration active.
- `POST /v2/predict-provider` — prédire le fournisseur approprié.
- `GET /v2/public-key/http` — récupérer les clés publiques HTTP.

## Comportement du proxy

Le proxy accepte les méthodes `GET`, `POST`, `PUT`, `PATCH`, `DELETE`, `HEAD` et `OPTIONS`.

```mermaid
flowchart TD
    Request["Requête /pawapay/<path>"] --> Options{"Méthode OPTIONS ?"}
    Options -->|Oui| Preflight["Réponse 204<br/>CORS géré par Flask"]
    Options -->|Non| Path{"Chemin contenant . ou .. ?"}
    Path -->|Oui| Invalid["HTTP 400<br/>Invalid path"]
    Path -->|Non| Filter["Filtrer les en-têtes autorisés"]
    Filter --> Upstream["Requête HTTPS vers pawaPay<br/>Timeout 10 s / 60 s"]

    Upstream --> Redirect{"Redirection 3xx ?"}
    Redirect -->|Oui| RedirectError["HTTP 502<br/>Unexpected upstream redirect"]

    Upstream --> Result{"Résultat réseau ?"}
    Result -->|Timeout| Timeout["HTTP 504<br/>GATEWAY_TIMEOUT"]
    Result -->|TLS invalide| SSL["HTTP 502<br/>SSL_ERROR"]
    Result -->|Connexion impossible| Connection["HTTP 502<br/>CONNECTION_ERROR"]
    Result -->|Autre erreur| Gateway["HTTP 502<br/>BAD_GATEWAY"]
    Result -->|Réponse reçue| Headers["Supprimer les en-têtes réservés au proxy"]
    Headers --> Response["Retourner statut, en-têtes et corps amont"]

    Preflight --> End(["Fin"])
    Invalid --> End
    RedirectError --> End
    Timeout --> End
    SSL --> End
    Connection --> End
    Gateway --> End
    Response --> End
```

Il :

- rejette les segments `.` et `..` dans le chemin ;
- répond immédiatement à `OPTIONS` avec le statut `204` ;
- transmet uniquement les en-têtes autorisés : `authorization`, `content-type`, `accept`, `content-digest`, `signature`, `signature-input`, `accept-signature` et `accept-digest` ;
- transmet les paramètres de requête et le corps brut ;
- applique un délai de connexion de 10 secondes et un délai de lecture de 60 secondes ;
- désactive les redirections automatiques ;
- vérifie le certificat TLS du serveur amont ;
- rejette les réponses HTTP 3xx avec `502` pour éviter toute redirection inattendue ;
- retire certains en-têtes de réponse afin de préserver les contrôles CORS locaux.

### Origines CORS autorisées

- `http://localhost:8080`
- `http://127.0.0.1:8080`

## Codes d’erreur du proxy

| HTTP | Code JSON | Situation |
|---:|---|---|
| 400 | `Invalid path` | Segment de chemin invalide. |
| 502 | `BAD_GATEWAY` | Erreur générale de communication amont. |
| 502 | `CONNECTION_ERROR` | Impossible de joindre pawaPay. |
| 502 | `SSL_ERROR` | Échec de vérification TLS. |
| 502 | `Unexpected upstream redirect` | Le serveur amont a renvoyé une redirection. |
| 504 | `GATEWAY_TIMEOUT` | Temps d’attente dépassé. |

## Sécurité

- Le projet est configuré pour l’environnement sandbox pawaPay ; ne lancez pas automatiquement des traitements de production.
- Le dossier `secrets/` est ignoré par Git.
- Le serveur écoute uniquement sur `127.0.0.1` par défaut.
- Le proxy ne doit pas être exposé directement sur Internet sans ajouter authentification, limitation de débit, journalisation sécurisée et configuration CORS adaptée.
- Les schémas du document OpenAPI sont inférés à partir d’exemples Postman : ils doivent être vérifiés avant une utilisation critique.

## Spécifications OpenAPI

Deux variantes sont disponibles :

- `pawaPay-openapi-detailed.json` : utilisée directement par l’interface actuelle ; décrit aussi bien le serveur sandbox direct que le proxy local.
- `pawaPay-openapi-proxy.json` : indique uniquement `/pawapay` comme serveur local.

Leurs métadonnées indiquent OpenAPI 3.0.3, Merchant API V2, version 2.0.0, avec authentification HTTP Bearer.

## Vérifications rapides

```bash
# Lancer le serveur
./execute.sh

# Vérifier l’application
curl -i http://127.0.0.1:8080/health

# Vérifier les fichiers autorisés
curl -I http://127.0.0.1:8080/pawaPay-openapi-detailed.json

# Vérifier une route proxifiée
curl -i \
  -H "Authorization: Bearer <TOKEN>" \
  http://127.0.0.1:8080/pawapay/v2/wallet-balances
```

## Dépannage

### Le serveur ne démarre pas

- Vérifier que Python 3 est installé : `python3 --version`.
- Vérifier qu’aucun autre processus n’utilise le port `8080`.
- Relancer `./execute.sh` pour recréer l’environnement virtuel si nécessaire.

### Les appels sont bloqués par CORS

- Confirmer que la page est ouverte sur `http://localhost:8080` ou `http://127.0.0.1:8080`.
- Vérifier que l’interface utilise le serveur `/pawapay` et non une URL externe bloquée.

### Les appels renvoient `502`

- Vérifier l’accès réseau au sandbox pawaPay.
- Vérifier que le jeton est valide et envoyé sous un en-tête `Authorization` Bearer.
- Examiner les journaux du serveur Flask pour identifier `timeout`, `SSL`, `connection` ou `bad gateway`.

### Les données reçues ne correspondent pas aux schémas

- Consulter directement la documentation officielle pawaPay.
- Mettre à jour les fichiers OpenAPI à partir de leur contrat source.
