# Projet IoT : Entrepôt connecté

**Équipe :** Florian Gauthier, Nicolas Jutzi, Nolann Martin, Oscar Mautin

> Lien d'origine (Google Doc) : [Spécifications du projet](https://docs.google.com/document/d/10F97CSDdal5gfRdvG8bsNeeOF2ouv7Lndnis1xaOf9Q/edit?tab=t.0#heading=h.gbivusewpmow)

---

## Objectif

Développer des frigos intelligents capables de transmettre des informations à une entité centrale (serveur).

### Capacités de chaque frigo
- Fournir au serveur des informations sur son taux de remplissage, les objets qu'il contient, l'état de sa batterie et une alerte en cas d'incendie.
- Faire clignoter des diodes pour guider un employé cherchant un objet présent dans le frigo ou pour signaler un incendie.

### Capacités de l'utilisateur sur l'IHM du serveur central
- Visualiser le taux de remplissage total ou de chaque frigo.
- Chercher un objet, vérifier qu'il est stocké et activer le guidage lumineux à la récupération.
- Obtenir des alertes en cas d'incendie ou de batterie faible.

---

## Contraintes

- **Scalabilité :** plusieurs frigos (au moins 3) peuvent être enregistrés et interconnectés avec le serveur sans problème.
- **Sans-fil :** les communications entre les frigos et le serveur sont sans-fil.
- **Identification dynamique :** les frigos identifient dynamiquement les objets qu'ils contiennent avec mise à jour automatique à chaque ajout ou retrait.
- **Autonomie énergétique :** les frigos n'étant pas branchés sur secteur, la gestion de la batterie est optimisée et des alertes sont envoyées lorsque la batterie est faible.
- **Mobilité :** les frigos sont mobiles, tout en restant dans la zone de couverture du réseau du serveur.

---

## Spécifications du serveur et de son IHM

### Architecture & réseau
- Le serveur tourne de façon continue (**Host**), hébergé sur une carte embarquée qui sert également l'IHM.
- Un redémarrage du serveur ou la panne d'un équipement ne perturbe pas le réseau, qui se reforme dynamiquement.
- Authentification des employés sur le serveur (login hashé).
- Fonctionnement client/serveur : les capteurs envoient la donnée dès qu'ils ont quelque chose à émettre.
- L'électronique des racks fonctionne sur batterie.
- L'électronique qui n'est pas directement liée au serveur communique via **CoAP**.

### Fonctionnalités de l'IHM
- Visualisation du remplissage global (en `%`) et du taux de remplissage / contenu détaillé par frigo.
- Barre de recherche pour vérifier si un objet est stocké et activer la diode de guidage (**Fonction Localiser**).
- Historique de présence des objets dans les tiroirs (logs).
- Réception d'alertes : incendie, batterie faible, remplissage à `100 %`.
- Cartographie des frigos avec notifications d'entrée/sortie.
- Distinction entre un tiroir vide et un capteur hors-service (`down`).

---

## Parcours utilisateur

1. **Chercher un objet :**
   - L'utilisateur accède à l'IHM et recherche l'objet souhaité.
   - Si l'objet n'est pas (ou plus) stocké, un message le lui indique.
   - Si l'objet est stocké, l'IHM indique quel frigo le contient et propose d'activer la diode de guidage.
   - Si l'utilisateur active le guidage, le serveur notifie le client : la diode correspondante s'allume pendant **30 secondes maximum** ou jusqu'à ce que l'objet soit récupéré.
2. **Alerte incendie :**
   - Si la température dépasse **70 °C**, les diodes du frigo concerné clignotent en **rouge** tant que la température reste supérieure à 70 °C et une notification est envoyée au serveur pour affichage sur l'IHM.
3. **Batterie faible :**
   - Les frigos envoient régulièrement l'état de leur batterie.
   - En cas de batterie faible, les diodes s'allument en **jaune** et une notification est envoyée puis affichée sur l'IHM.

---

## Spécifications des frigos

### Design des frigos
- Tous les frigos sont identiques dans leur structure et leurs capacités.
- Chaque frigo possède **3 racks / tiroirs** (architecture type rack serveur ; chaque objet correspond à un bac rangeable dans n'importe quel slot).
- Chaque frigo dispose de **3 diodes multicolores** réparties sur sa hauteur, fixées sur le châssis du frigo (et non sur le tiroir). Elles clignotent individuellement pour guider une recherche, ou ensemble pour signaler un incendie ou une batterie faible.

### Électronique nécessaire
- **Capteurs de présence** : 1 par tiroir
- **Lecteurs RFID** : 1 par tiroir
- **Capteur de chaleur / température** : détection d'incendie (`> 70 °C`)
- **LED multicolores** : 1 par tiroir (collée sur la structure du frigo)
- **Batterie** (amovible / débranchable) : 1 par frigo
- **Bipeur** : 1 par frigo
- **Câblage** pour l'alimentation électrique
- **Cartes embarquées** : piste **ESP8266** pour les frigos (et éventuellement en relais serveur, ou **Raspberry Pi** / machine hôte pour héberger le serveur et l'IHM web)

---

## Répartition des tâches & Notes de conception

### Répartition initiale
- **Nico :** définition du besoin, conception architecture / partenaires, partie serveur.
- **Nolann :** programmation des frigos.
- **Florian :** modélisation 3D (Blender) des frigos et des objets (bacs).
- **Tous :** définition de la stack et des technologies de communication.

### Notes issues des discussions
- **Tags RFID :** 4 puces disponibles initialement (issues de rouleaux de filament, 2 par rouleau). Possibilité de demander des puces réinscriptibles aux professeurs pour couvrir la capacité cible (ex. 3 frigos × 3 objets = 9 puces, ou 3 frigos / 4 objets).
- **Modélisation Blender :** frigo à 3 emplacements type rack serveur avec bacs standardisés ; prévoir l'intégration des capteurs RFID, de présence et de chaleur.
- **Hébergement serveur / IHM :** un site web complet sur ESP8266 étant limité, envisager soit un ESP8266 en relais avec serveur hébergé sur PC portable, soit une Raspberry Pi dédiée.

---

## Roadmap

### 14/12/2026 — Première session (`14h00–15h45`)
- Soumettre notre sujet aux professeurs
- Valider la stack technologique et les modèles 3D
- Valider la maquette de l'IHM
- Terminer le framework agentique (contexte, skills)
- Valider la liste de courses

### 04/01/2027 — Deuxième session (`14h00–18h00`)
- Tout le backend et le front-end fonctionnent

### 15/01/2027 — Troisième session (`14h00–18h00`)
- L'infrastructure physique est assemblée
- Les tests en conditions réelles fonctionnent
- Le rapport est généré

### 18/01/2027 — Quatrième session (`14h00–15h45`)
- Livrable complet, prêt à être rendu
- Présentation orale structurée (niveau `draft+` / `master-`)

### 25/01/2027 — Rendu & Présentation

---

## Backlog Nico

### URGENT
- Faire le front de l'IHM
- Proposer une stack techno complète pour chaque feature

### MOYEN
- Faire le back de l'IHM
- Structurer la présentation orale
