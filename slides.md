---
theme: seriph
background: https://images.unsplash.com/photo-1557804506-669a67965ba0?ixlib=rb-4.0.3&ixid=M3wxMjA3fDB8MHxwaG90by1wYWdlfHx8fGVufDB8fHx8fA%3D%3D&auto=format&fit=crop&w=2074&q=80
class: text-center
highlighter: shiki
lineNumbers: true
info: |
  ## Intégration DV360
  Présentation technique de l'intégration complète Display & Video 360
drawings:
  persist: false
transition: slide-left
title: DV360 - Intégration complète
mdc: true
---

# 📺 DV360 - Intégration complète

Conception technique pour l'automatisation des campagnes YouTube & Partners

<div class="pt-12">
  <span @click="$slidev.nav.next" class="px-2 py-1 rounded cursor-pointer" hover="bg-white bg-opacity-10">
    Commencer <carbon:arrow-right class="inline"/>
  </span>
</div>

---
layout: two-cols
---

# 🎯 Vue d'ensemble

Intégration complète de DV360 dans le système de diffusion Additi

::right::

### Périmètre fonctionnel

- ✅ Création automatique de campagnes DV360
- ✅ Création automatique d'Insertion Orders (IO)
- ✅ Upload automatique de vidéos sur YouTube
- ✅ Génération de fichiers SDF pour Line Items
- ✅ Export SDF pour finalisation par le trafic

<v-click>

### Environnement

**Advertiser ID** : `7744688621` (production)

</v-click>

---

# ⚠️ Contraintes techniques

<v-clicks>

- **Line Items** : création impossible par API
  - Nécessite l'utilisation de **SDF** (Structured Data Files)
  - Génération automatique + import manuel par le trafic

- **Format vidéo** : MP4 obligatoire
  - Upload via YouTube Data API v3
  - Privacy status : `unlisted` (non répertorié)

- **Identifiants temporaires SDF**
  - Format : `ext[xxx]` pour entités non créées
  - Remplacés par DV360 lors de l'import

</v-clicks>

---

# 📊 Gestion des statuts

<div class="overflow-auto max-h-100">

| Statut Directus | Action DV360 | Remarques |
|---|---|---|
| **À téléverser** | Upload vidéo YouTube | Récupération `video_id` |
| **Téléversé** | - | Vidéo prête |
| **À réserver** | Création Campaign + IO | Via API DV360 |
| **Réservée** | - | Campaign & IO créés |
| **À programmer** | Création LI par trafic | Import SDF manuel avec `video_id` |
| **Programmée** | - | Line Item actif |

</div>

<v-click>

### Routage du bouquet

| Bouquet | Code | File | Ad Server |
|---|---|---|---|
| YouTube | `YOUTUBE` | Digital | DV360 |

</v-click>

---
layout: center
class: text-center
---

# 🔄 Flux de création complet

Workflow end-to-end de la création d'une campagne DV360

---

```mermaid {scale: 0.7}
sequenceDiagram
    participant Directus
    participant WorkerD as Worker Diffusion
    participant WorkerC as Worker Création
    participant Adlinks
    participant DV360
    participant YouTube
    participant Trafic
    
    Directus->>WorkerD: RabbitMQ (diffusion à_réserver)
    WorkerD->>Adlinks: POST /api/dv360/prestation/
    Adlinks->>DV360: Créer Campaign
    Adlinks->>DV360: Créer Insertion Order
    Adlinks-->>WorkerD: {campaign_id, io_id}
    WorkerD->>Directus: Update diffusion (réservée)

    Directus->>WorkerC: RabbitMQ (création à_téléverser)
    WorkerC->>Adlinks: POST /api/dv360/.../videos
    Adlinks->>YouTube: Upload vidéo
    YouTube-->>Adlinks: {video_id}
    Adlinks-->>WorkerC: {video_id}
    WorkerC->>Directus: Update création (téléversé)

    Trafic->>Adlinks: GET /prestations/{id}/export-sdf
    Adlinks-->>Trafic: ZIP (3 fichiers SDF)
    Trafic->>DV360: Import SDF manuel
    DV360-->>Trafic: Line Items créés
    Trafic->>Directus: Update (programmée + external_id)
```

---

# 📋 API Adlinks - Création Campaign & IO

### Route

```http
POST /api/dv360/prestations/
Content-Type: application/json
```

<v-click>

### Payload d'entrée

```json {all|2|3-4|5|6-9|10-13}
{
  "id_ref_prestation": 12345,
  "nom": "Additi - TDTE0 - Client X - janvier 2026 - DEM-789",
  "date_debut": "2026-01-15",
  "date_fin": "2026-02-28",
  "budget": 1000.00,
  "performance": {
    "type": "cpm",
    "valeur": 5.00
  },
  "rythme_diffusion": {
    "periode": "global",
    "type": "uniforme"
  }
}
```

</v-click>

---

# 🗺️ Mapping des champs sources

<div class="text-sm">

| Champ API | Source | Transformation |
|---|---|---|
| `id_ref_prestation` | `prestation.id` | Direct |
| `nom` | `prestation.external_libelle` | Direct |
| `date_debut` | `diffusion.date_debut` | ISO 8601 |
| `date_fin` | `diffusion.date_fin` | ISO 8601 |
| `budget` | `diffusion.budget` | Decimal (euros) |
| `performance.type` | `diffusion.unite_quantite` | Voir transformations |
| `performance.valeur` | `diffusion.quantite_programmee` | Direct |
| `rythme_diffusion.periode` | `diffusion.periode_rythme_diffusion` | ⚠️ **Nouveau champ** |
| `rythme_diffusion.type` | `diffusion.type_rythme_diffusion` | ⚠️ **Nouveau champ** |

</div>

---

# 🔄 Transformations des valeurs

### Performance type

```
"clic"       → "cpc"
"cpm"        → "cpm"
"impression" → "cpm"
default      → erreur de validation
```

<v-click>

### Rythme diffusion

**Période** → DV360 `pacingPeriod`
```
"quotidien" → "PACING_PERIOD_DAILY"
"global"    → "PACING_PERIOD_FLIGHT"
```

**Type** → DV360 `pacingType`
```
"uniforme"  → "PACING_TYPE_EVEN"
"anticipe"  → "PACING_TYPE_AHEAD"
"immediat"  → "PACING_TYPE_ASAP"
```

</v-click>

---

# 📊 Mapping Campaign DV360

<div class="text-sm">

### Champs principaux

| Champ API | Champ DV360 | Règle |
|---|---|---|
| `nom` | `displayName` | `env==test ? 'DEV ' + nom : nom` |
| _(fixe)_ | `entityStatus` | `ENTITY_STATUS_PAUSED` |
| _(fixe)_ | `frequencyCap.unlimited` | `true` |

### Campaign Goal

| Champ API | Champ DV360 | Valeurs |
|---|---|---|
| _(fixe)_ | `campaignGoal.campaignGoalType` | `CAMPAIGN_GOAL_TYPE_BRAND_AWARENESS` |
| `performance.type` | `performanceGoal.performanceGoalType` | `PERFORMANCE_GOAL_TYPE_CPM` ou `CPC` |
| `performance.valeur` | `performanceGoalAmountMicros` | `valeur × 1 000 000` |

</div>

---

# 📊 Mapping Insertion Order (IO)

<div class="text-sm">

### Champs principaux

| Champ API | Champ DV360 | Règle |
|---|---|---|
| _(auto)_ | `campaignId` | ID retourné par création Campaign |
| `nom` | `displayName` | `{nom} - youtube` |
| _(fixe)_ | `entityStatus` | `ENTITY_STATUS_DRAFT` |
| _(fixe)_ | `frequencyCap.unlimited` | `true` |

### Pacing & KPI

| Champ API | Champ DV360 |
|---|---|
| `rythme_diffusion.periode` | `pacing.pacingPeriod` |
| `rythme_diffusion.type` | `pacing.pacingType` |
| `performance.type` | `kpi.kpiType` |
| `performance.valeur` | `kpi.kpiAmountMicros` (× 1M) |

</div>

---

# 🎬 Upload vidéos sur YouTube

### Route API

```http
POST /api/dv360/prestations/{idRefPrestation}/line-items/{idRefDiffusion}/creations/videos
Content-Type: application/json
```

<v-click>

### Payload

```json
{
  "nom": "Ma vidéo publicitaire",
  "uri": "s3://bucket/path/to/video.mp4"
}
```

</v-click>

<v-click>

### Mapping YouTube Data API v3

| Champ API | Champ YouTube | Valeur |
|---|---|---|
| `nom` | `snippet.title` | Direct |
| _(copie)_ | `snippet.description` | Copie du titre |
| _(fixe)_ | `status.privacyStatus` | `unlisted` |

</v-click>

---

# 📁 Génération fichiers SDF

### Principe des identifiants temporaires

Format `ext[xxx]` pour entités non créées dans DV360

<v-click>

```php
// Nettoyage des IDs métier
$sanitizedMetierId = diffusion.metier_id.removeAllNonAlphanumeric()
// "DI-1234" → "DI1234"

$sanitizedVisuelId = visuel.metier_id.removeAllNonAlphanumeric()
// "VI-6789" → "VI6789"

// Génération des IDs temporaires
Line Item ID = "ext" + $sanitizedMetierId
  → "extDI1234"

Ad Group ID = "ext" + $sanitizedMetierId + "adgroup"
  → "extDI1234adgroup"

Ad ID = "ext" + $sanitizedMetierId + $sanitizedVisuelId + "ad"
  → "extDI1234VI6789ad"
```

</v-click>

---

# 📄 Fichiers SDF générés

<v-clicks>

### **SDF-LineItems.csv** (146 colonnes)
- Configuration du Line Item TrueView
- Budget, pacing, ciblage géographique
- Paramètres TrueView (formats, inventory, etc.)

### **SDF-AdGroups.csv** (50 colonnes)
- Groupes d'annonces
- Ciblage démographique
- Ciblage chaînes YouTube

### **SDF-AdGroupAds.csv** (30 colonnes)
- Annonces individuelles avec `video_id`
- URL de destination
- Textes (titre, accroche, CTA)

</v-clicks>

---

# 📤 Export SDF via API

### Route

```http
GET /prestations/{prestationId}/export-sdf
Accept: application/zip
```

<v-click>

### Réponse

```
Status: 200 OK
Content-Type: application/zip
Content-Disposition: attachment; filename="prestation_{id}_sdf_{timestamp}.zip"

Contenu du ZIP :
├── SDF-LineItems.csv
├── SDF-AdGroups.csv
└── SDF-AdGroupAds.csv
```

</v-click>

---

# 🔄 Workflow complet trafic

<v-clicks depth="2">

1. **Notification** (mail ou Campaign Monitor)
   - Campagne créée et prête à finaliser

2. **Téléchargement SDF**
   - `GET /prestations/{id}/export-sdf`
   - Récupération du ZIP

3. **Import dans DV360**
   - Via interface SDF de DV360
   - Création automatique des entités

4. **Remplacement des IDs**
   - DV360 remplace `ext*` par IDs réels

5. **Mise à jour Directus**
   - Statut → `programmée`
   - Ajout `external_id` du Line Item

</v-clicks>

---

# 🗄️ Modifications du modèle de données

### Nouveaux champs dans `diffusion`

| Champ | Type | Valeurs | Obligatoire |
|---|---|---|---|
| `periode_rythme_diffusion` | enum | `quotidien`, `global` | ✅ |
| `type_rythme_diffusion` | enum | `uniforme`, `anticipe`, `immediat` | ✅ |

<v-click>

### Systèmes impactés

- ✅ **Directus** : ajout champs dans collection
- ✅ **API Gestion Commerciale** : modèle `Diffusion`
- ✅ **API Diffusion** : modèle `Diffusion`

</v-click>

---

# 🎬 Gestion des chaînes YouTube

### 💡 Solution recommandée : Référentiel Critères

<v-clicks>

**Implémentation**

1. **Référentiel Critères**
   - Nouvelle catégorie : `"Chaînes YouTube"`
   - Premier groupe : `"Toutes les chaînes"`

2. **Modèle Diffusion**
   - Ajout caractéristique : `chaines_youtube`

3. **Génération SDF**
   - AdGroup colonne 12 : récupère les chaînes du critère

✅ Pas de nouveau référentiel
✅ Permet catégories/personas
✅ Cohérent avec l'architecture

</v-clicks>

---

# ⚠️ Gestion des erreurs

<div class="text-sm">

| Scénario | Rollback | Action |
|---|---|---|
| **Échec création Campaign** | Aucun | Log + notification + retry RabbitMQ |
| **Échec création IO** | Supprimer Campaign | DELETE via API DV360 |
| **Échec upload YouTube** | Supprimer Campaign + IO | Notification équipe création |
| **Échec génération SDF** | - | Validation + log détaillé |

</div>

<v-click>

### Validations obligatoires

```
✓ diffusion.budget > 0
✓ diffusion.quantite_programmee > 0
✓ diffusion.date_debut < diffusion.date_fin
✓ diffusion.unite_quantite in ['clic', 'cpm', 'impression']
✓ diffusion.periode_rythme_diffusion in ['quotidien', 'global']
✓ diffusion.type_rythme_diffusion in ['uniforme', 'anticipe', 'immediat']
✓ Au moins une zone géographique ou rayon défini
```

</v-click>

---

# 📊 Bilan et réel délivré

### Route API

```http
GET /api/dv360/insertions/rapports/reel-delivre
```

<v-click>

### Query String

- `insertion_ids[]` : Liste des IDs d'insertions (UUID)
- `date_debut` : Date de début (ISO)
- `date_fin` : Date de fin (ISO) - optionnel
- `attributs[]` : Métriques à récupérer
- `ventilations[]` : Dimensions souhaitées

</v-click>

<v-click>

**Avantage** : Pas besoin de `diffusion.external_id`  
Filtrage par `insertion_order_id` = `prestation.external_id`

</v-click>

---

# 📊 Métriques disponibles

<div class="grid grid-cols-2 gap-4">

<div>

### Attributs

| Adlinks | DV360 Metric |
|---|---|
| `impressions` | `METRIC_IMPRESSIONS` |
| `vues_engagees` | `METRIC_TRUEVIEW_VIEWS` |
| `cout` | `METRIC_BILLABLE_COST_ADVERTISER` |

</div>

<div>

### Ventilations

| Adlinks | DV360 Filter |
|---|---|
| `line_item` | `FILTER_LINE_ITEM` |
| `support` | `FILTER_DEVICE_TYPE` |
| `site` | `FILTER_PLACEMENT_NAME_ALL_YOUTUBE_CHANNELS` |

</div>

</div>

---

# 🔧 Paramétrage par environnement

| Paramètre | REC1 | PREPROD | PRODUCTION |
|---|---|---|---|
| `YOUTUBE_AD4_ADVERTISER_ID` | `7744688621` | `7744688621` | `7744688621` |
| `prefixe_nom_campagne` | `[REC1]` | `[PREPROD]` | _(vide)_ |
| `youtube_privacy` | `unlisted` | `unlisted` | `unlisted` |
| `campaign_status` | `PAUSED` | `PAUSED` | `PAUSED` |
| `io_status` | `DRAFT` | `DRAFT` | `DRAFT` |

---

# 📚 Standards de nommage

### Campagnes

```
Format: [{ENV}] - Additi - TD{secteur} - {client} - {mois} {année} - {demande_id} - AD4YOUTUBE - {impressions}imps

Exemple:
[PREPROD] - Additi - TDTE0 - ACME Corp - janvier 2026 - DEM-12345 - AD4YOUTUBE - 200000imps
```

<v-click>

### Insertion Orders

```
Format: {nom_campagne} - youtube
```

</v-click>

<v-click>

### Line Items

```
Format: {diffusion.external_libelle}
```

</v-click>

---
layout: two-cols
---

# 🎯 Prochaines étapes

### Phase 1 : Modèle de données
- [ ] Ajout champs rythme diffusion
- [ ] MAJ API GC & Diffusion

### Phase 2 : Développement Adlinks
- [ ] Route création Campaign/IO
- [ ] Route upload YouTube

::right::

### Phase 3 : Génération SDF
- [ ] Validation gestion chaînes
- [ ] Implémentation générateur
- [ ] Route export SDF

### Phase 4 : Notification
- [ ] Email automatique
- [ ] Tests end-to-end
- [ ] Documentation trafic

### Phase 5 : Monitoring
- [ ] Métriques Prometheus
- [ ] Dashboard Grafana

---
layout: center
class: text-center
---

# Questions ?

Présentation technique - Intégration DV360

<div class="pt-12">
  <a href="https://additi.atlassian.net/wiki/spaces/GDLD/pages/3828678766/" target="_blank" class="text-sm opacity-50 hover:opacity-100">
    Documentation Confluence complète
  </a>
</div>

