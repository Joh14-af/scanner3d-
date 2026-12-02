# Cahier des charges

## 1. Objectif
Décrire en une phrase ce que le scanner doit faire.

## 2. Contraintes
| Critère | Valeur visée | Remarques |
|---|---|---|
| Taille max de l'objet | ... x ... x ... mm | |
| Précision visée | ... mm | à valider avec une sphère étalon |
| Répétabilité | ... mm | |
| Temps de scan max | ... min | |
| Budget plafond | ... EUR | |
| Délai | ... mois | |
| Types de surfaces | mates / brillantes / sombres | |

## 3. Architecture retenue
Ligne laser + caméra + plateau tournant (à justifier dans docs/architecture.md).

## 4. Sécurité
- Laser classe 1 ou 2, ou carter si classe supérieure
- Ne jamais diriger le faisceau vers les yeux

## 5. Critères de réussite
- [ ] Un objet de référence est scanné et maillé
- [ ] Écart mesuré sur la sphère étalon <= valeur visée
- [ ] Procédure de calibration documentée et reproductible
