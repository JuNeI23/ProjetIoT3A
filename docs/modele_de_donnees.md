# 8. Modèle de données

| **Entité**       | **Attributs principaux**                                                                         |
| ---------------- | ------------------------------------------------------------------------------------------------ |
| Frigo            | id, name, status, battery_level, temperature_raw, temperature_display, thermal_status, last_seen |
| Emplacement      | id, fridge_id, slot_number, status                                                               |
| Objet / bac      | id, name, rfid_uid, description, current_slot_id                                                 |
| Mesure thermique | id, fridge_id, raw_value, displayed_value, timestamp, sensor_status                              |
| Événement        | id, event_type, object_id, slot_id, fridge_id, timestamp                                         |
| Alerte           | id, fridge_id, alert_type, severity, status, timestamp, resolved_at                              |
| Utilisateur      | id, username, password_hash, role                                                                |

## 8.1 Taux de remplissage

Taux d’un frigo = (nombre d’emplacements occupés / nombre d’emplacements disponibles) × 100.

Taux global = (nombre total d’emplacements occupés / nombre total d’emplacements disponibles) × 100.

Avec trois frigos de trois emplacements, le calcul global porte sur neuf emplacements. Si un frigo est hors ligne ou des emplacements sont en anomalie, l’IHM doit indiquer que la valeur est partielle ou que l’état n’est pas connu, plutôt que de compter ces emplacements comme vides.

## 8.2 Données thermiques

- Stocker l’horodatage de chaque mesure.
- Conserver la valeur brute du capteur pour traçabilité.
- Si une transformation de démonstration est utilisée, conserver aussi la valeur transformée et la formule/paramétrage applicable.
- Associer à chaque mesure un statut : normal, seuil dépassé, capteur indisponible ou mesure invalide.
- Définir une fréquence d’échantillonnage et une durée de conservation adaptées au démonstrateur.
