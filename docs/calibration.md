# Procédure de calibration

Version 0.1, 25 décembre 2026. Statut : procédure théorique, pas encore essayée sur le matériel réel.

La simulation (`docs/simulation.md`) montre que la précision finale dépend surtout de la calibration. Cette procédure en décrit les trois étapes, avec les valeurs à atteindre.

## 1. Ce qu'on calibre et pourquoi

| Étape | Ce qu'on obtient | Pourquoi |
|---|---|---|
| A. Caméra | focale, centre optique, distorsion (matrice K) | Transformer un pixel en direction dans l'espace |
| B. Plan laser | équation du plan n·X = d0 dans le repère caméra | Un pixel éclairé appartient à ce plan : l'intersection rayon-plan donne le point 3D |
| C. Axe du plateau | direction et position de l'axe de rotation | Remettre toutes les tranches dans le même repère en les faisant tourner autour de l'axe |

Repère caméra (convention OpenCV) : x vers la droite, y vers le bas, z vers l'avant.

## 2. Tolérances à viser

Chaque erreur prise seule, pour rester sous 0,5 mm au total ; on vise deux fois plus serré, car les erreurs s'additionnent.

| Grandeur | Limite seule | Objectif pratique |
|---|---|---|
| Distance du plan laser | 0,2 mm | ≤ 0,1 mm |
| Position de l'axe du plateau | 0,3 mm | ≤ 0,15 mm |
| Angle caméra-laser | 0,6° | ≤ 0,3° |
| Focale | 1 % | ≤ 0,5 % |
| Erreur de reprojection du damier | n/a | RMS ≤ 0,3 px |

## 3. Conditions à respecter pour toutes les étapes

- Mise au point de la caméra **verrouillée** (autofocus désactivé), puis ne plus y toucher. Même résolution pour toutes les images.
- Caméra, laser et plateau fixés sur le châssis. Après tout déplacement ou tout choc, recalibrer.
- Damier imprimé sur papier épais, **collé sur une surface plane et rigide** (plaque de verre, MDF, plaque imprimée en 3D bien plate). Un damier qui gondole fausse tout.
- Mesurer la taille d'une case avec un pied à coulisse sur le damier imprimé (l'impression peut être mise à l'échelle). Noter la valeur réelle.
- Lumière ambiante faible et stable pour l'étape B.

## 4. Étape A : calibration de la caméra

1. Choisir un damier, par exemple 9 x 6 coins intérieurs (10 x 7 cases) avec des cases de 25 mm.
2. Prendre 15 à 25 photos du damier immobile, en variant la position (centre, bords, coins de l'image), la distance et l'inclinaison (jusqu'à environ 45°).
3. Détecter les coins (`cv2.findChessboardCorners`, puis `cv2.cornerSubPix`) et calibrer (`cv2.calibrateCamera`).
4. Critère d'acceptation : erreur de reprojection RMS ≤ 0,3 px. Sinon, supprimer les images aberrantes et recommencer.
5. Sauvegarder K et les coefficients de distorsion (fichier `.npz`).

## 5. Étape B : plan laser

1. Poser le damier dans la zone de travail, à plusieurs poses différentes (au moins 8, inclinées de façons variées).
2. Pour chaque pose, prendre deux images sans bouger le damier : laser éteint, puis laser allumé.
3. Image laser éteint : `cv2.solvePnP` donne la pose du damier, donc l'équation du plan du damier dans le repère caméra.
4. Image laser allumé : détecter la ligne avec `laser_line.py` (fond = image laser éteint). Chaque pixel (u, v) de la ligne définit un rayon ; son intersection avec le plan du damier donne un point 3D situé sur le plan laser.
5. Rassembler tous les points 3D de toutes les poses et ajuster un plan par moindres carrés (décomposition en valeurs singulières).
6. Critère d'acceptation : résidu RMS du plan ≤ 0,1 mm. Les poses doivent couvrir des inclinaisons différentes, sinon le plan est mal déterminé.

## 6. Étape C : axe du plateau

1. Fixer le damier à plat sur le plateau.
2. Faire tourner le plateau par pas connus (par exemple 12 positions de 30°), prendre une image à chaque pas, calculer la pose du damier (`solvePnP`).
3. Les centres du damier décrivent un cercle. Ajuster un plan à ces points : sa normale donne la **direction de l'axe**. Ajuster un cercle dans ce plan : son centre donne un **point de l'axe**.
4. Vérifier avec les angles : l'angle entre deux poses consécutives doit valoir le pas commandé (30°), à 0,2° près. Un écart indique du jeu mécanique ou une perte de pas du moteur.
5. Critère d'acceptation : résidu du cercle ≤ 0,15 mm et angle mesuré à 0,2° du pas commandé.

## 7. Validation

1. **Sphère étalon** (bille de roulement ou sphère imprimée poncée, diamètre mesuré au pied à coulisse), rendue mate. Scanner, ajuster une sphère : écart sur le diamètre ≤ 0,5 mm (EP2), écart-type ≤ 0,3 mm (EP3).
2. **Répétabilité** : 10 scans successifs, comparaison nuage à nuage dans CloudCompare (EP4).
3. **Pièce test à congés** de 2, 3 et 5 mm : mesurer le rayon sur le nuage et comparer (EP8).
4. Consigner tous les résultats dans `docs/validation.md` et dans le journal.

## 8. Quand recalibrer

- Après tout choc, démontage ou changement de la caméra, du laser ou du plateau.
- Si on touche à la mise au point ou au zoom.
- Si la sphère étalon donne un écart supérieur à la limite.

## 9. Fichiers à écrire

| Fichier | Rôle | Statut |
|---|---|---|
| `software/calibration/laser_line.py` | Détection de la ligne laser | Fait |
| `software/calibration/calibrate_camera.py` | Étape A | À écrire |
| `software/calibration/calibrate_laser_plane.py` | Étape B | À écrire |
| `software/calibration/calibrate_axis.py` | Étape C | À écrire |
| `software/calibration/calibration.npz` | Résultats (K, plan, axe) | Produit par les scripts |

Avant d'avoir le damier et le matériel, les scripts peuvent être testés sur des images synthétiques (simulation).
