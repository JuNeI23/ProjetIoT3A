# IHM de l'entrepôt connecté

FastAPI + SQLite (`backend/`), React + TypeScript (`frontend/`). Sans `SERIAL_PORT`, trois frigos sont simulés.

## Lancer

    cd frontend && npm install && npm run build
    cd ../backend
    python3 -m venv .venv && . .venv/bin/activate
    pip install -r requirements.txt
    uvicorn app:app --port 8000

Puis ouvrir http://localhost:8000. Avec la passerelle : `SERIAL_PORT=/dev/ttyUSB0 uvicorn app:app`.
Accès depuis le réseau local : ajouter `--host 0.0.0.0` (sans connexion : réseau de démo seulement).

Tests : `pytest` dans `backend/`.

## Protocole série proposé (à valider avec Nolann)

Un JSON par ligne, 115200 bauds. Frigo vers serveur, au changement et au moins toutes les 5 s :

    {"type":"state","fridge":1,"battery":90,"temp":5.0,"slots":[{"slot":1,"present":true,"uid":"A1"}]}

Serveur vers frigo :

    {"type":"locate","fridge":1,"slot":1,"on":true}

Le firmware coupe lui-même la LED au retrait du bac et après 30 s.

## Choix provisoires

- Température affichée = brute + 17 (`TEMP_GAIN`, `TEMP_OFFSET`). Seuil 70, réarmement 65 (`TEMP_ALERT`, `TEMP_REARM`).
- Batterie faible sous 20 %, frigo hors ligne après 15 s.
- La doc dit à la fois « le backend reçoit le CoAP » (3.3) et « liaison série » (3.4) : série retenue.

## Pas encore fait

- Cartographie des frigos.
- Démarrage automatique (Docker Compose, à confirmer).
- Purge des anciennes mesures de température.
- Essai avec le matériel.
