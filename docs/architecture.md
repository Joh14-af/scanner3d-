# Architecture du scanner 3D

Version 0.1, 11 décembre 2026
Ce document justifie les choix techniques. Il se met à jour au fil du projet (une décision modifiée = une entrée dans `docs/journal.md`).

## 1. Principe retenu

Triangulation par **ligne laser** : un laser projette une ligne sur l'objet, une caméra fixe observe la déformation de cette ligne, et chaque point de la ligne est converti en coordonnées 3D. Un plateau tournant présente l'objet sous tous les angles : la rotation fournit la troisième dimension.

### Alternatives écartées

| Option | Raison du rejet |
|---|---|
| Photogrammétrie seule | Précision et reproductibilité plus faibles, dépend fortement de la texture ; gardée comme exercice complémentaire. |
| Lumière structurée | Plus précise mais plus complexe (projecteur, synchronisation, calibration projecteur) et plus chère ; piste d'évolution. |
| Scanner à main (SLAM) | Hors de portée pour un premier projet, calibration et suivi de pose trop lourds. |

## 2. Schéma bloc

```
                      +-----------------------+
                      |  PC (Python)          |
                      |  capture, calibration |
                      |  triangulation, mesh  |
                      +----+-------------+----+
                           |             |
                        USB (vidéo)   USB (série)
                           |             |
                  +--------v---+    +----v-------------------+
                  |  Caméra    |    |  Microcontrôleur       |
                  |  (fixe)    |    |  (Arduino / ESP32)     |
                  +------------+    +----+--------------+----+
                                         |              |
                                   STEP/DIR/EN        ON/OFF (MOSFET)
                                         |              |
                                  +------v------+   +---v-------+
                                  | Driver pas  |   |  Laser    |
                                  | à pas       |   |  ligne    |
                                  +------+------+   +-----------+
                                         |
                                  +------v------+
                                  | Moteur NEMA |
                                  | + plateau   |
                                  +-------------+
          Alimentation 12 V : driver et moteur ; 5 V (via la carte) : laser et logique
```

## 3. Choix de composants et justification

| Fonction | Choix de départ | Justification |
|---|---|---|
| Caméra | Webcam USB HD, mise au point verrouillée | Disponible, peu chère, interface simple sous OpenCV |
| Laser | Ligne rouge 650 nm, 5 V, ≤ 1 mW si possible | Bien détecté par la plupart des capteurs, coût faible, sécurité |
| Rotation | NEMA17 + driver en 1/16 de micro-pas | 3200 pas/tour, soit 0,11° par pas : pas de réducteur nécessaire |
| Contrôle | Arduino Nano ou ESP32 | Simple, bien documenté, communication série facile |
| Structure | MDF/bois + pièces imprimées | Peu coûteux, modifiable, rigide si bien dimensionné |

## 4. Géométrie du montage

Définition des repères :
- **Repère caméra** (C) : origine au centre optique, axe Z le long de l'axe optique, X vers la droite, Y vers le bas (convention OpenCV).
- **Repère plateau** (T) : origine au centre du plateau, axe Z de l'axe de rotation (vertical).
- **Plan laser** : défini dans (C) par un vecteur normal unitaire `n` et une distance `d0` à l'origine.

Paramètres de conception à fixer par simulation :
- distance de travail caméra-objet : environ 250 à 400 mm ;
- angle α entre l'axe optique de la caméra et le plan laser : environ 30° (35 à 45° si on veut plus de précision en profondeur, mais plus d'ombres) ;
- hauteur de la caméra et inclinaison pour voir tout l'objet.

## 5. Triangulation (modèle mathématique)

Pour un pixel `(u, v)` détecté sur la ligne laser, avec la matrice intrinsèque `K` :

1. Rayon de vue dans (C) : `r = K⁻¹ · [u, v, 1]ᵀ`
2. Intersection avec le plan laser (`n · X = d0`) : `X_C = (d0 / (n · r)) · r`
3. Passage au repère plateau avec la pose de l'axe (`R_CT`, `t_CT`, issue de la calibration) : `X_T = R_CTᵀ · (X_C − t_CT)`
4. Compensation de la rotation du plateau à l'angle θ (autour de Z) : `X_final = Rz(−θ) · X_T`

Les profils de tous les angles, une fois ramenés dans le même repère, forment le nuage de points de l'objet.

## 6. Ordre de grandeur de la résolution

Pour une webcam HD (1280 x 720, champ horizontal d'environ 65°), la focale vaut environ 1000 pixels. À 300 mm :
- 1 pixel correspond à environ 0,3 mm latéralement ;
- en profondeur, avec α = 30°, 1 pixel correspond à environ 0,3 / sin 30° = 0,6 mm ;
- avec un sub-pixel de 0,1 pixel, on tombe théoriquement vers **0,06 mm**.

La précision réelle sera **plus faible** (calibration, jeu mécanique, bruit). C'est la raison d'être de la simulation et des essais de validation. Ces valeurs sont des estimations à vérifier.

## 7. Communication PC ↔ microcontrôleur

Liaison série (115200 bauds), commandes texte terminées par un retour à la ligne :

| Commande | Effet | Réponse |
|---|---|---|
| `LASER 1` / `LASER 0` | allume / éteint le laser | `OK` |
| `STEP n` | tourne de n micro-pas (négatif = sens inverse) | `OK` après la fin du mouvement |
| `SPEED v` | règle la vitesse | `OK` |
| `HOME` | recale la référence angulaire (si capteur de fin de course) | `OK` |
| `STATUS` | état du système | `STATUS ...` |

Le PC attend `OK` avant de capturer, ce qui évite les images floues pendant le mouvement.

## 8. Séquence d'un scan

1. Laser éteint : image de référence (fond).
2. Pour chaque angle θ : mouvement, attente de la fin, laser allumé, capture, laser éteint (option), capture.
3. Détection de la ligne laser (soustraction du fond, seuillage, centre de masse par colonne).
4. Triangulation, rotation inverse, accumulation dans le nuage.
5. Filtrage, maillage, export PLY / STL.

## 9. Budget d'erreur préliminaire

| Source | Effet | Parade |
|---|---|---|
| Résolution du pixel et détection sub-pixel | bruit de profondeur | Bonne exposition, filtrage, laser fin |
| Calibration intrinsèque (K, distorsion) | erreur systématique | Plus de 15 images variées, RMS < 0,5 px |
| Plan laser mal estimé | déformation globale | Calibration sur damier, vérification sur objets connus |
| Axe de rotation mal localisé | recalage entre profils, « doublage » des surfaces | Calibration dédiée de l'axe |
| Jeu ou balourd du plateau | décalages d'angle | Roulement, plateau centré, test à vide |
| Pas moteur perdus | erreur angulaire cumulée | Courant du driver correct, vitesse modérée |
| Vibrations, dérive thermique | bruit lent | Structure rigide, pause avant capture |
| Lumière ambiante | faux points | Pièce sombre, fond noir mat, filtre éventuel |

## 10. Décisions ouvertes

- Caméra définitive (webcam actuelle ou autre).
- Angle α et distance de travail exacts (résultat de la simulation).
- Matériau du plateau et des supports (MDF ou impression 3D).
- Besoin d'un capteur de fin de course pour la référence angulaire.
- Choix entre Arduino Nano et ESP32.
