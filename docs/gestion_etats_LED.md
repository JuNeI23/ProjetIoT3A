# 9. Priorités de signalisation LED et buzzers

| **Priorité** | **État**                  | **Signalisation proposée**                                                        |
| ------------ | ------------------------- | --------------------------------------------------------------------------------- |
| 1            | Alerte thermique critique | Rouge clignotant sur le frigo ; guidage inhibé                                    |
| 2            | Guidage d’un bac          | Vert clignotant sur la LED de l’emplacement                                       |
| 3            | Fonctionnement normal     | LED éteinte                                                                       |
| 4            | Emplacement occupé / vide | Indication principalement dans l’IHM (bleu / vert selon la convention de travail) |

Les conventions de couleur dans l’IHM et sur les LEDs physiques ne doivent pas être confondues. Le firmware arbitre localement les priorités : une commande de guidage ne peut pas écraser une alerte thermique.
