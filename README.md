# Scanner 3D à ligne laser et plateau tournant

Projet d'ingénierie : concevoir, construire et valider un scanner 3D low-cost
(ligne laser + caméra + plateau tournant) pour numériser des objets de 5 à 20 cm.

**État d'avancement : phase 0 (cadrage)**

## Objectifs
- Construire un scanner fonctionnel avec un budget inférieur à 80 EUR
- Maîtriser toute la chaîne : optique, mécanique, électronique, calibration, traitement
- Mesurer et documenter la précision réelle (sphère étalon, répétabilité)

## Roadmap
- [ ] Phase 0 : cadrage et choix d'architecture
- [ ] Phase 1 : prérequis (calibration caméra, triangulation)
- [ ] Phase 2 : approvisionnement du matériel
- [ ] Phase 3 : modélisation, simulation, conception CAO
- [ ] Phase 4 : réalisation (mécanique, électronique, firmware, logiciel)
- [ ] Phase 5 : tests et validation
- [ ] Phase 6 : évolutions

## Structure du dépôt
- `docs/` : cahier des charges, journal de bord, documentation
- `hardware/` : CAO, pièces à imprimer, liste de composants (BOM.csv)
- `firmware/` : code du microcontrôleur
- `software/` : capture, calibration, reconstruction
- `tests/` : scripts et résultats de validation
- `data/` : petits scans d'exemple

## Licence
Logiciel : MIT.
