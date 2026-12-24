# Simulation de triangulation : résultats et choix de conception

Version 0.1, 17 décembre 2026
Script : `software/simulation/triangulation_sim.py` (numpy, matplotlib). Figures : `docs/img/`.

## 1. Modèle

- Caméra à sténopé idéale (sans distorsion), regardant horizontalement ; axe du plateau vertical, à la distance D de la caméra.
- Plan laser vertical **contenant l'axe**, faisant l'angle α avec l'axe optique de la caméra (vu de dessus) ; source laser à 350 mm de l'axe, côté caméra.
- Détection de la ligne laser ligne par ligne, avec un bruit sub-pixel σu sur la position horizontale.
- Reconstruction par intersection rayon-plan, puis rotation inverse selon l'angle du plateau (formules de `docs/architecture.md`, section 5).

Validation : la formule analytique de la profondeur,
`σs = (D + s·cos α)² / (f · D · sin α) · σu`,
est comparée à un Monte-Carlo en triangulation 3D complète (20 000 tirages) : écarts inférieurs à 1 % (0,0616 contre 0,0614 mm à s = −75 mm ; 0,0929 contre 0,0936 mm à s = 0 ; 0,1306 contre 0,1302 mm à s = +75 mm).

## 2. Résultats

### 2.1 Bruit de profondeur (σu = 0,2 px, au centre de l'objet, α = 30°)

| Caméra | f (px) | D = 250 mm | D = 300 mm | D = 350 mm | D = 400 mm |
|---|---|---|---|---|---|
| Webcam 720p, champ 65° | 1005 | 0,100 mm | 0,119 mm | 0,139 mm | 0,159 mm |
| USB 1080p, champ 65° | 1507 | 0,066 mm | 0,080 mm | 0,093 mm | 0,106 mm |
| USB 5 Mpx, champ 65° | 2034 | 0,049 mm | 0,059 mm | 0,069 mm | 0,079 mm |

Augmenter α de 30° à 45° réduit ce bruit d'environ 30 % (le bruit varie en 1/sin α), mais augmente les zones d'ombre.

Sur la sphère étalon (rayon 25 mm, 360 profils, α = 30°, D = 350 mm, caméra 1080p) :

| σu (px) | Δ diamètre (mm) | Résidu RMS (mm) |
|---|---|---|
| 0,05 | 0,000 | 0,016 |
| 0,1 | 0,000 | 0,032 |
| 0,2 | 0,000 | 0,064 |
| 0,5 | 0,000 | 0,160 |
| 1,0 | 0,000 | 0,320 |

Le bruit de détection seul ne biaise pas le diamètre ; il épaissit la « coque » du nuage. Sur du métal brillant, σu peut dépasser 0,5 px : la matité artificielle est donc indispensable pour tes pièces mécaniques.

### 2.2 Erreurs de calibration (une seule à la fois, sans bruit)

| Erreur injectée | Valeur | Δ diamètre | Résidu RMS | Tolérance pour ≤ 0,1 mm* | Tolérance pour ≤ 0,5 mm* |
|---|---|---|---|---|---|
| Angle α | 0,5° | −0,41 mm | 0,10 mm | 0,12° | 0,6° |
| Distance D | 1 mm | +0,14 mm | 0,00 mm | 0,7 mm | 3,5 mm |
| Focale | 1 % | −0,47 mm | 0,00 mm | 0,2 % | 1 % |
| Position de l'axe dans le plan laser | 0,5 mm | +0,76 mm | 0,10 mm | 0,07 mm | 0,33 mm |
| Décalage du plan laser par rapport à l'axe | 0,5 mm | +1,19 mm | 0,18 mm | 0,04 mm | 0,21 mm |

\* Extrapolation linéaire, pour chaque erreur prise seule. Les erreurs s'ajoutent : pour un budget total de 0,5 mm, il faut répartir (par exemple 0,2 mm par source) et viser des tolérances environ deux fois plus serrées que la dernière colonne.

### 2.3 Cadrage (marge de 15 %, α = 30°)

| Taille de l'objet (cube englobant) | Caméra | D minimale | mm par pixel à D min |
|---|---|---|---|
| 50 mm | 720p ou 1080p, 65° | 111 mm | 0,11 (720p), 0,07 (1080p) |
| 50 mm | 5 Mpx, 65° | 91 mm | 0,045 |
| 100 mm | 720p ou 1080p, 65° | 222 mm | 0,22 (720p), 0,15 (1080p) |
| 100 mm | 5 Mpx, 65° | 182 mm | 0,09 |
| 150 mm | 720p ou 1080p, 65° | 333 mm | 0,33 (720p), 0,22 (1080p) |
| 150 mm | 5 Mpx, 65° | 272 mm | 0,13 |

La distance minimale est fixée par le champ **vertical** de la caméra (la ligne laser doit tenir en hauteur). Elle doit rester supérieure à la distance minimale de mise au point de l'objectif.

### 2.4 Durée d'un scan (hypothèse : 0,6 s par profil)

| Pas du plateau | Profils | Écart entre profils au rayon max. (objet de 150 mm) | Durée |
|---|---|---|---|
| 0,5° | 720 | 0,93 mm | 7,2 min |
| 1,0° | 360 | 1,85 mm | 3,6 min |
| 1,8° | 200 | 3,33 mm | 2,0 min |

## 3. Conclusions et choix proposés

1. **Le bruit de détection n'est pas le facteur limitant** : 0,05 à 0,15 mm sur toute la plage D = 250 à 400 mm, α = 30°, dès la caméra 720p. **La calibration et la stabilité mécanique le sont.** Le tableau 2.2 montre que viser 0,5 mm exige de connaître le plan laser et l'axe du plateau à environ 0,2 mm et l'angle à environ 0,3°.
2. **Angle α = 30°**, avec un support permettant de régler entre 25° et 40°. Au-delà, le gain de précision est faible par rapport à l'augmentation des ombres sur les pièces à cavités.
3. **Distance D réglable de 200 à 400 mm**, à fixer selon la taille des pièces (tableau 2.3). Pour des pièces de 100 mm, D ≈ 250 mm convient.
4. **Caméra : 1080p au minimum**, avec mise au point verrouillable. Une caméra 5 Mpx (format 4:3) permet de se rapprocher et de diviser le pas de mesure par 1,5 à 2, ce qui aide pour les petits détails. Le critère décisif reste la qualité de l'objectif et la stabilité de la mise au point.
5. **Conception mécanique** : le plan laser et la caméra doivent être solidaires d'un châssis rigide, sans dérive entre la calibration et le scan (supports serrés, pas de pièces flexibles). Les tolérances d'impression comptent peu si la procédure de calibration mesure le plan laser et l'axe à partir des données ; la **rigidité et la répétabilité** comptent beaucoup.
6. **Surfaces** : sur métal brillant, σu monte vite (0,5 à 1 px donne 0,16 à 0,32 mm de bruit) : prévoir le spray matifiant dans le protocole.

## 4. Limites du modèle

- Caméra idéale sans distorsion (supposée corrigée par la calibration) ; caméra de niveau, à la hauteur du centre de l'objet.
- Axe de rotation supposé vertical et parfaitement aligné avec le plan laser : une sphère ne révèle pas une inclinaison de l'axe, qui sera à tester sur un objet non symétrique (cube, cylindre).
- Pas de jeu mécanique, de vibrations, ni de pas moteur perdus.
- Bruit de détection supposé gaussien et identique partout ; le speckle du laser et la réflectance de la surface le font varier en réalité.
- Les tolérances du tableau 2.2 sont des extrapolations linéaires, à confirmer par les essais réels.

## 5. Suite

- Mettre à jour `docs/architecture.md` (angle, distance, critères de caméra) et le cahier des charges si nécessaire.
- Rédiger la procédure de calibration (`docs/calibration.md`) : caméra, plan laser, axe du plateau.
- Valider ces prévisions sur le prototype par la sphère étalon, puis par un cube et un cylindre.
