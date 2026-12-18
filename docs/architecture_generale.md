# 3. Architecture générale

## 3.1 Architecture matérielle et logicielle

Architecture client-serveur distribuée. Chaque frigo dispose d’un ESP8266 qui collecte les capteurs et pilote les actionneurs. Les trois ESP8266 des frigos communiquent en Wi-Fi avec une quatrième ESP8266 centrale. Cette passerelle est reliée au laptop par USB (liaison série). Le laptop héberge le backend, la base de données et l’IHM, accessible depuis son navigateur.

Laptop (FastAPI, React, SQLite) ⇄ USB / série ⇄ ESP8266 centrale ⇄ Wi-Fi / CoAP ⇄ ESP8266 des frigos 1, 2 et 3

## 3.2 Serveur central

- Le laptop héberge l’IHM Web et l’API ; l’ESP8266 centrale fait la passerelle entre le réseau des frigos et la liaison USB série.
- Recevoir les données transmises par la passerelle USB série et envoyer les commandes aux frigos via celle-ci.
- Centraliser et persister inventaire, mesures, événements et alertes.
- Détecter les frigos hors ligne à partir de leur heartbeat.
- Gérer l’authentification et l’historisation.
- Démarrer automatiquement après redémarrage.

## 3.3 Stack technologique

| **Composant**     | **Technologie envisagée**        | **Rôle**                                               |
| ----------------- | -------------------------------- | ------------------------------------------------------ |
| Microcontrôleur   | ESP8266                          | Acquisition capteurs et pilotage des actionneurs       |
| Firmware          | C++ / Arduino                    | Logique embarquée                                      |
| Communication IoT | CoAP sur UDP/IP, Wi-Fi           | Échange frigo–serveur                                  |
| Serveur           | Système d’exploitation du laptop | Hébergement local                                      |
| Backend           | Python / FastAPI                 | API, logique métier, réception CoAP et alertes         |
| Frontend          | React / TypeScript               | IHM Web simple                                         |
| Persistance       | SQLite                           | Inventaire, événements, mesures, alertes, utilisateurs |
| Déploiement       | Docker Compose (à confirmer)     | Démarrage et supervision des services                  |
| Accès utilisateur | HTTP sur TCP/IP / navigateur     | Accès laptop au serveur                                |

## 3.4 ESP8266 centrale et liaison USB série

La quatrième ESP8266 joue le rôle de passerelle centrale. Elle communique sans fil avec les trois ESP8266 embarquées dans les frigos et est reliée physiquement au laptop par USB. Le laptop exécute l’application serveur (FastAPI), la base SQLite et l’IHM Web (React/TypeScript).

La liaison USB est utilisée comme port série (UART via USB). Un programme côté laptop lit les messages de la passerelle et lui transmet les commandes. Le format des messages (par exemple JSON délimité par une fin de ligne), le débit série, le mécanisme d’acquittement et le protocole de communication frigos–passerelle restent à fixer et à tester.

Points de vigilance : identifier le port série de manière stable ; gérer les déconnexions USB et la reconnexion ; ne pas supposer que le port est toujours /dev/ttyUSB0 ; documenter les droits d’accès au port sur Linux ; prévoir un heartbeat et une synchronisation d’état à la reprise.