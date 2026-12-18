# 2. Contraintes du système
## 2.1 Contraintes fonctionnelles
1. Le système supporte au minimum 3 frigos ; chaque frigo possède 3 emplacements.
2. Chaque emplacement contient au maximum un bac identifié.
3. L’inventaire est actualisé automatiquement à chaque ajout ou retrait.
4. Un bac ne peut être associé qu’à un seul emplacement à un instant donné.
5. Le système distingue un emplacement vide, occupé, en anomalie et un frigo hors ligne. Une commande de guidage peut être envoyée depuis l’IHM.
6. Les alertes et mesures thermiques sont historisées avec horodatage.
## 2.2 Contraintes techniques
1. Communications sans fil entre frigos et serveur via Wi-Fi local.
2. ESP8266 pour le contrôle des capteurs et actionneurs des frigos.
3. Laptop pour héberger la base de données et l’IHM ; une quatrième ESP8266 centrale est reliée au laptop par USB.
4. Fonctionnement local sans dépendance obligatoire à Internet.
5. Redémarrage du serveur et des frigos sans reconfiguration manuelle.
6. Reconnexion automatique des frigos après interruption réseau.
7. Équipements mobiles dans la zone de couverture Wi-Fi.
