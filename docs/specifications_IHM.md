# 4. Spécifications fonctionnelles de l’IHM

L’interface doit privilégier la clarté et l’intuitivité : peu de pages, une recherche visible et des états lisibles. Le design détaillé reste volontairement simple.

## 4.1 Dashboard

- Taux de remplissage global et par frigo.
- Nombre de frigos connectés / hors ligne.
- Nombre d’alertes actives.
- Température courante de chaque frigo, avec indicateur de statut thermique.
- État général du système.

## 4.2 Recherche d’objet

- L’utilisateur saisit le nom ou l’identifiant du bac.
- Le serveur recherche l’objet dans l’inventaire.
- Si l’objet est absent, l’IHM affiche un message explicite.
- Si l’objet est présent, l’IHM indique le frigo et l’emplacement.
- L’utilisateur peut cliquer sur « Localiser ».
- La LED du tiroir correspondant clignote.
- Le guidage s’arrête au bout de 30 secondes maximum ou dès le retrait du bac.

## 4.3 Vue des frigos

- Identifiant et statut de connexion.
- Taux de remplissage et niveau de batterie.
- Température actuelle et statut associé (normal, seuil dépassé, donnée indisponible).
- Contenu de chaque emplacement et état des capteurs.
- Visualisation simple de la structure à trois emplacements.

## 4.4 Historique

- Ajout et retrait d’un bac.
- Mesures de température horodatées (selon fréquence retenue).
- Déclenchement et résolution d’alertes thermiques.
- Activation du guidage.
- Déconnexion et reconnexion.

## 4.5 Alertes

- Température au-dessus du seuil configuré.
- Frigo hors ligne.
- Remplissage maximal.
- Anomalie de détection RFID / présence.
- Capteur de température indisponible ou mesure incohérente.