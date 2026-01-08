# Mes Choix Techniques

Ce document reflete l'état de mes reflexions au cours du test.


##  Objectifs du test à remplir

- Modéliser BusShift et BusStop
- Pas de chevauchements bus/chauffeur
- Interface admin pour créer/modifier les trajets
- Minimum 2 arrêts par trajet

##   Modélisation

### 1. Structure des modèles

BusShift 
├── Bus (1)
├── Driver (1)
└── BusStop (2 min -  indéfini).
    └── Place (1)

**BusShift**
-  id (PrimaryKey)
- `bus` (ForeignKey => Bus, PROTECT)
- `driver` (ForeignKey => Driver, PROTECT)
- Properties calculées : `departure_time`, `arrival_time`, `total_duration`

**BusStop**
- id (PrimaryKey)
- `shift` (ForeignKey → BusShift, CASCADE)
- `place` (ForeignKey → Place, CASCADE)
- `time` (DateTimeField)
- `order` (PositiveIntegerField) 

**Justification du champ `order`** :
- Garantit l'ordre des arrêts indépendamment du temps
- Rends l'ordre plus explicite que la validation


## Stratégie on_delete

### Bus/Driver / PROTECT 

- Un bus avec des trajets historiques ne doit pas pouvoir être supprimé
- Protection des data
- soft delete préférable?

### BusStop / CASCADE

- Un arrêt sans trajet n'a pas de sens
- Simplification de la gestion

##  Interface Admin

### Choix : TabularInline

**Alternatives considérées :**
1.  Modèles séparés => UX horrible, pas de vue d'ensemble
2. TabularInline => Vue tableau intégrée
3. StackedInline =>Trop verbeux pour plusieurs arrêts et obligation de scroll
4. Drag & drop => Trop coûteux en temps

**Avantages du TabularInline :**
- Vue d'ensemble du trajet sur une page
- Impossible de créer des arrêts orphelins
- Validation du minimum 2 arrêts via FormSet
- UX claire et intuitive

##  Contraintes à valider

### 1. Pas de chevauchements bus/driver

 Deux trajets se chevauchent si l'un commence avant que l'autre ne se termine.
`start1 < end2 AND start2 < end1`

Idéalement il faudrait valider au niveau du modele ET de l'admin
Par manque de temps on privilégie LA ROBUSTESSE

Une validation seule au niveau de l'admin est plus risquée: 

- Ne valide pas les données par script malveillant
- Ne protége pas l'API
- Ne valide pas les data crée dans le shell
- Ou data crées par des tests.

Dans l'idéal il devrait y avoir double validation front + back.

### 2. Minimum 2 arrêts par trajet

**Validation via FormSet** : La validation se fait au niveau du FormSet car le BusShift.save() n'est pas rappelé après l'ajout des stops inline dans l'admin.

##  Améliorations Futures

###  Admin / UX

1. **Améliorer la vue**
   - Visualisation graphique des plannings par bus/chauffeur
   - Drag & drop pour réorganiser les shifts
   - Vue timeline pour détecter visuellement les conflits

2. **Fonction Duplication de shifts**
   - Action admin "Dupliquer ce trajet"

3. **Filtres plus avancés** (dates, trajet, lieu)
   - Filtrer par plage de dates
   - Filtrer par durée de trajet
   - Recherche par lieu


### Backend / Archi

1. **Validation de l'ordre chronologique**
   - Vérifier que `time[n] < time[n+1]`
   - Cohérence entre `order` et `time`

2. **Tests unitaires supplémentaires (les 4 plus critiques)**
 
   -  **Shifts back-to-back** (10h-12h puis 12h-14h) : valider le comportement souhaité
   - **Modification d'un stop créant un conflit** : s'assurer que l'édition est bien validée
   -  **empêcher les doublons** :
   - **Suppression d'un stop** : bloquer si le shift n'a que 2 stops

3. **Soft delete**
   - Garder l'historique des trajets supprimés pour analytics

4. **API**

   - Endpoints (GET et POST) pour BusShift et BusStop

5. **Contraintes**
   - Check constraint : `order >= 0`
   - Check constraint : durée trajet < 24h

##  Ce que j'aurais aimé faire différement:
Renforcer la validation Backend des 2 arrêts pour plus de robustesse. Et ajouter une validation frontend pour les chevauchements.

Mieux committer le code.
