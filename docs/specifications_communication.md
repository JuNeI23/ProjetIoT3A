# 7. Spécifications de communication

## 7.1 Communication montante

- ID du frigo et état de connexion.
- Inventaire.
- Événements d’ajout/retrait.
- Température brute et, si nécessaire, température transformée pour la simulation.
- Alertes et états de retour à la normale.
- Heartbeat périodique.

Les changements d’état sont envoyés dès leur détection. La fréquence de transmission des mesures périodiques sera déterminée lors des essais afin de concilier réactivité, charge réseau et autonomie.

## 7.2 Communication descendante

- Activation / arrêt du guidage par emplacement.
- Paramètres de démonstration configurables (seuil thermique, durée de guidage, intervalle de mesure), selon faisabilité.

## 7.3 Ressources CoAP proposées

| **Ressource**   | **Fonction**                      |
| --------------- | --------------------------------- |
| /status         | État général et heartbeat         |
| /inventory      | Inventaire des emplacements       |
| /temperature    | Mesure et état thermique          |
| /alerts         | État des alertes                  |
| /slots/1/locate | Commande de guidage emplacement 1 |
| /slots/2/locate | Commande de guidage emplacement 2 |
| /slots/3/locate | Commande de guidage emplacement 3 |

Les ressources sont une proposition d’interface ; méthodes CoAP (GET, POST, PUT), format de payload (JSON ou autre), port et mécanisme de confirmation restent à fixer en équipe. CoAP utilise typiquement UDP/IP ; les échanges Web de l’IHM utilisent HTTP sur TCP/IP.

## 7.4 Résilience

- Reconnexion Wi-Fi automatique.
- Identifiant stable et unique par frigo.
- Heartbeat et timeout serveur pour déterminer l’état hors ligne.
- Synchronisation de l’état complet des emplacements à la reconnexion.
- Mise en file locale des événements importants si le réseau est indisponible, dans la limite des capacités de l’ESP8266.
- Redémarrage automatique des services serveur.
- Un frigo hors ligne n’est jamais interprété comme vide ; ses données sont signalées comme périmées.
