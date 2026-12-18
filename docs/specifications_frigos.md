# 6. Spécifications des frigos

## 6.1 Design physique

Chaque frigo est identique dans sa structure et sa capacité : trois emplacements pour bacs, trois LEDs RGB réparties sur sa hauteur, un contrôleur embarqué et un capteur de température. Les modèles 3D seront conçus sous Blender.

- Faciliter l’accès aux emplacements et aux bacs.
- Prévoir une zone d’intégration des lecteurs RFID et capteurs de présence.
- Faciliter l’accès à l’électronique.
- Prévoir le montage et le câblage du capteur thermique.

Les ESP8266 peuvent être considérées comme alimentées sur secteur !

## 6.2 Électronique nécessaire

| **Composant**          | **Quantité / frigo** | **Fonction**                   |
| ---------------------- | -------------------- | ------------------------------ |
| ESP8266                | 1                    | Contrôleur principal           |
| Lecteur RFID           | 3                    | Identification des bacs        |
| Tag RFID               | 3 minimum            | Identifiant des objets         |
| Capteur de présence    | 3                    | Détection de l’occupation      |
| LED RGB                | 3                    | Guidage et signalisation       |
| Capteur de température | 1                    | Mesure thermique               |
| Batterie               | 1                    | Alimentation de l’électronique |
| Câblage                | Selon besoin         | Interconnexion                 |

| **Composant serveur**            | **Quantité** | **Fonction**                            |
| -------------------------------- | ------------ | --------------------------------------- |
| Laptop                           | 1            | Serveur central                         |
| Alimentation adaptée             | 1            | Alimentation du serveur                 |
| Stockage du laptop               | 1            | Système et déploiement                  |
| Routeur Wi-Fi dédié (recommandé) | 1            | Réseau de démonstration stable          |
| Laptop                           | Au moins 1   | Accès à l’IHM et administration via SSH |
