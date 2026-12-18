# 1. Objectif du projet
Nous développons un système d’entrepôt connecté composé de frigos intelligents capables d’identifier automatiquement les objets qu’ils contiennent et de transmettre leur état à une entité centrale.
Chaque frigo dispose de plusieurs emplacements de stockage instrumentés. Les objets sont stockés dans des bacs identifiables par RFID. Le serveur central collecte les informations, centralise les données et met à disposition des employés une interface utilisateur permettant de consulter l’inventaire, de localiser des objets et de recevoir des alertes.

## 1.1 Fonctionnalités des frigos
- Identifier dynamiquement les bacs présents grâce à des lecteurs RFID.
- Détecter automatiquement l’ajout et le retrait d’un bac.
- Transmettre au serveur le taux de remplissage et l’inventaire.
- Mesurer, transmettre la température du frigo ; signaler les dépassements de seuil.
- Faire clignoter une LED et allumer buzzer pour guider un employé vers un bac recherché.
- Signaler visuellement une situation thermique critique.
- Conserver localement les informations ou événements nécessaires en cas de coupure réseau, puis synchroniser à la reconnexion.
- Afficher des informations via un petit-écran
Sur chaque frigidaire, un petit écran indiquera des informations importantes. En voici quelques exemples potentiels : 
- Température du frigidaire
- Lorsqu’un objet recherché est localisé dans le frigo, mettre le numéro / la position du tiroir qui contient le 
- le taux de remplissage du frigo / des tiroirs
- Les alertes textuelles


## 1.2. Fonctionnalités du serveur central
- Visualiser le taux de remplissage global et individuel des frigos.
- Consulter l’inventaire et rechercher un objet par nom ou identifiant.
- Afficher la localisation d’un objet et activer son guidage lumineux.
- Visualiser la température courante de chaque frigo et son historique.
- Recevoir et afficher les alertes de température, remplissage, anomalie et indisponibilité.
- Consulter l’historique des entrées/sorties, mesures thermiques et alertes.
- Afficher l’état de chaque frigo et de chacun de ses emplacements.
