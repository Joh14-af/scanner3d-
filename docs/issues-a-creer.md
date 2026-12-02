# Issues à créer sur GitHub

Une issue par ligne ci-dessous. Les cases à cocher `- [ ]` dans le corps de
l'issue deviennent une barre de progression automatique.

## Jalon 0 : Cadrage
- Rédiger le cahier des charges
- Choisir et justifier l'architecture (docs/architecture.md)
- Créer le dépôt et la structure de base

## Jalon 1 : Prérequis
- Installer Python, OpenCV, Open3D
- Calibrer la webcam avec un damier (script + erreur de reprojection)
- Écrire un script de détection du centre d'une ligne laser (sub-pixel)
- Simuler la triangulation (angle caméra/laser, résolution théorique)

## Jalon 2 : Matériel
- Compléter hardware/BOM.csv avec prix et liens
- Récupérer ou commander les composants

## Jalon 3 : Conception
- Concevoir le châssis et les supports en CAO
- Concevoir le plateau tournant
- Établir le budget d'erreur

## Jalon 4 : Réalisation
- Imprimer et assembler la mécanique
- Câbler l'électronique (moteur, driver, laser)
- Écrire le firmware (pilotage du moteur, commandes série)
- Écrire le logiciel de capture
- Calibrer le plan laser et l'axe du plateau
- Implémenter la triangulation et la fusion des profils
- Nettoyer et mailler le nuage de points

## Jalon 5 : Validation
- Scanner une sphère étalon et mesurer l'écart
- Mesurer la répétabilité (10 scans)
- Tester surfaces brillantes, sombres, cavités
- Rédiger le bilan de précision
