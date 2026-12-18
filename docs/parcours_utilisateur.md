# 5. Parcours utilisateur et règles métier

## 5.1 Recherche et guidage

Le serveur fournit l’emplacement de l’objet et transmet une commande à l’ESP8266 du frigo concerné. Le firmware pilote la LED locale. La durée maximale de guidage est de 30 secondes ; le retrait détecté localement doit arrêter immédiatement le guidage, sans attendre la confirmation serveur.

## 5.2 Surveillance thermique

Chaque frigo mesure sa température et en transmet périodiquement la valeur au serveur. Le franchissement d’un seuil doit également déclencher un envoi événementiel.

Le projet prévoit une amplification ou une simulation de la température pour la démonstration : la valeur mesurée de 5 °C doit représenter une température de salle ambiante dans le scénario. La transformation mathématique (offset, gain ou table de correspondance), le seuil d’alerte et l’unité affichée doivent être spécifiés avant l’implémentation. L’IHM et les logs devront idéalement distinguer la mesure brute de la valeur simulée/présentée.

- Définir un seuil thermique configurable pour le scénario de démonstration.
- Déclencher une alerte lors du franchissement vers le haut du seuil.
- Maintenir l’alerte tant que la valeur reste dans l’état critique.
- Déclencher un événement de retour à la normale lorsque la température repasse sous un seuil de réarmement (hystérésis recommandée pour éviter le clignotement d’état).
- Afficher la valeur courante, l’état thermique et l’heure de dernière mesure.
- Historiser les mesures et les transitions d’état.
- En cas de perte du capteur ou de valeur invalide, afficher « température indisponible » et générer une anomalie.

Le comportement de LED/buzzer en alerte thermique doit être défini en cohérence avec la priorité des états. La température simulée ne doit pas être présentée comme une température réelle de conservation alimentaire.

## 5.4 Remplissage maximal

Lorsque les trois emplacements d’un frigo sont occupés, le taux de remplissage atteint 100 % et une alerte est créée au passage à l’état « plein » (pas de notification répétée tant que l’état ne change pas).