# Cahier des charges : scanner 3D à ligne laser et plateau tournant

Version 0.3, 25 décembre 2026
Statut : hypothèses validées les 12 et 25 décembre 2026 ; points encore ouverts en section 11

## 1. Contexte et objectif

Projet d'ingénierie visant à concevoir, construire et valider un scanner 3D à bas coût, capable de numériser de petits objets sous forme de nuage de points, puis de maillage (STL).

Objectifs pédagogiques et techniques :
- maîtriser toute la chaîne : optique, mécanique, électronique, firmware, calibration, traitement 3D ;
- mesurer et documenter la **précision réelle** de l'appareil, pas seulement la précision théorique ;
- produire un dépôt GitHub documenté, reproductible par un tiers.

## 2. Périmètre

**Cible prioritaire** : pièces mécaniques (pièces usinées, moulées ou imprimées), en vue de la rétro-ingénierie.

**Inclus**
- scanner de bureau à ligne laser, caméra fixe et plateau tournant motorisé ;
- logiciel de capture, de calibration et de reconstruction (Python) ;
- export du résultat en nuage de points (PLY) et en maillage (STL) ;
- procédure de calibration et protocole de validation.

**Exclus (version 1)**
- scan d'objets de plus de 15 cm ;
- surfaces transparentes ; les surfaces métalliques brillantes ou sombres sont traitées avec une matité artificielle (spray ou poudre) ;
- scan à main levée ;
- reconstruction automatique d'un modèle CAO paramétrique (hors périmètre, étape ultérieure possible).

## 3. Exigences fonctionnelles

| Réf. | Exigence |
|---|---|
| EF1 | Le plateau tourne de façon contrôlée, par pas angulaires réglables. |
| EF2 | À chaque pas, le système capture une image avec laser et, si besoin, une image sans laser (soustraction du fond). |
| EF3 | Le logiciel détecte la ligne laser avec une précision sub-pixel. |
| EF4 | Le logiciel calcule les coordonnées 3D par triangulation et assemble tous les profils en un nuage de points unique. |
| EF5 | Le logiciel exporte le résultat en PLY et en STL. |
| EF6 | Une procédure de calibration documentée fournit : paramètres de la caméra, plan laser, axe de rotation du plateau. |
| EF7 | Un seul script ou une seule commande lance un scan complet. |

## 4. Exigences de performance

| Réf. | Critère | Valeur visée | Méthode de vérification |
|---|---|---|---|
| EP1 | Volume de l'objet | max. 150 x 150 x 150 mm | Essai sur un objet aux dimensions limites |
| EP2 | Justesse | écart sur le diamètre d'une sphère étalon ≤ 0,5 mm | Sphère de diamètre connu, ajustement par moindres carrés |
| EP3 | Bruit | écart-type de l'ajustement de la sphère ≤ 0,3 mm | Idem |
| EP4 | Répétabilité | écart entre 10 scans successifs ≤ 0,3 mm | Comparaison nuage à nuage (CloudCompare) |
| EP5 | Durée d'un scan | mode standard (pas 0,5°, 720 profils) ≤ 10 minutes ; mode fin (pas 0,25°, 1440 profils) ≤ 15 minutes | Chronométrage |
| EP6 | Résolution angulaire | ≤ 1° par pas, réglable jusqu'à 0,25° | Contrôle du firmware |
| EP7 | Surfaces | pièces mécaniques imprimées en 3D, mates (PLA, PETG) ; autres matériaux (métal usiné, aluminium) en second temps, avec spray matifiant | Essais sur plusieurs matériaux, avec et sans spray |
| EP8 | Détails fins | congé de rayon 2 mm restitué (au moins 5 points sur l'arc) : pixel ≤ 0,2 mm sur la pièce (caméra ≥ 1080p) et pas ≤ 0,5° à 75 mm de l'axe | Pièce test avec congés de 2, 3 et 5 mm, mesure du rayon sur le nuage |

## 5. Contraintes

| Contrainte | Valeur |
|---|---|
| Budget | pris en charge par l'école, complété par de la récupération ; repère de 80 à 100 € pour rester reproductible |
| Délai | échéance maximale de 12 mois (décembre 2027) ; objectif : terminer le plus tôt possible, trajectoire visée mi-mai 2027 |
| Temps disponible | quelques heures par semaine, rythme étudiant |
| Fabrication | imprimante 3D accessible ; découpe simple |
| Logiciels | gratuits ou open source uniquement |
| Alimentation | 12 V continu, faible puissance |
| Environnement | utilisation en intérieur, lumière ambiante atténuée, fond noir mat |

## 6. Sécurité

- Laser de classe 1 ou 2 (≤ 1 mW) de préférence ; pour un laser de classe 3R, **carter obligatoire** autour de la zone de scan.
- Ne jamais diriger le faisceau vers les yeux, ni vers des surfaces réfléchissantes non maîtrisées.
- Interrupteur ou arrêt d'urgence coupant l'alimentation du laser.
- Alimentation 12 V avec fusible ou protection ; câblage isolé.
- Les réglages du laser s'effectuent à puissance réduite, avec lunettes adaptées (650 nm) si disponibles.

## 7. Livrables

| Livrable | Emplacement dans le dépôt |
|---|---|
| Scanner fonctionnel | physique |
| Fichiers CAO et pièces imprimables | `hardware/cad/`, `hardware/stl/` |
| Liste de composants chiffrée | `hardware/BOM.csv` |
| Schéma de câblage | `hardware/electronics/` |
| Firmware | `firmware/` |
| Logiciel de capture, calibration, reconstruction | `software/` |
| Procédure de calibration | `docs/calibration.md` |
| Rapport de validation (précision mesurée) | `tests/` et `docs/validation.md` |
| Journal de bord | `docs/journal.md` |

## 7 bis. Critères de réussite

- [ ] Un objet de référence est scanné, nettoyé et exporté en STL.
- [ ] La justesse mesurée sur la sphère étalon respecte EP2.
- [ ] La répétabilité mesurée respecte EP4.
- [ ] Le budget final est inférieur ou égal au plafond.
- [ ] Un tiers peut reproduire la calibration et un scan avec la documentation seule.

## 8. Risques et parades

| Risque | Probabilité | Impact | Parade |
|---|---|---|---|
| Surfaces métalliques brillantes ou sombres (cible principale) | élevée | élevé | Spray ou poudre matifiante, réglage d'exposition, éventuellement laser vert, plusieurs passes |
| Calibration imprécise (plan laser, axe du plateau) | élevée | élevé | Procédure rigoureuse, mesures répétées, vérification sur sphère |
| Jeu ou balourd du plateau | moyenne | élevé | Roulement adapté, plateau centré, test à vide |
| Mise au point de la caméra qui dérive | moyenne | élevé | Verrouillage mécanique, recalibration à chaque changement |
| Ligne laser peu visible (lumière ambiante, surface) | moyenne | moyen | Fond noir, pièce sombre, filtre ou réglage d'exposition |
| Dépassement de budget | moyenne | moyen | Récupération, achats tardifs, BOM suivi |
| Manque de temps | moyenne | moyen | Jalons courts, priorité au noyau fonctionnel |
| Pièces imprimées trop souples ou imprécises | faible | moyen | Épaisseurs généreuses, réglages d'impression validés |

## 9. Planning prévisionnel

| Jalon | Contenu | Période indicative |
|---|---|---|
| J0 | Cadrage : cahier des charges, architecture | 11 au 20 décembre 2026 |
| J1 | Prérequis : calibration webcam, détection laser, simulation de triangulation | décembre 2026 à janvier 2027 |
| J2 | Matériel : BOM chiffrée, achats, récupération | janvier à février 2027 |
| J3 | Conception : CAO, budget d'erreur | février à mars 2027 |
| J4 | Réalisation : mécanique, électronique, firmware, logiciel, calibration | mars à avril 2027 |
| J5 | Validation : sphère étalon, répétabilité, cas difficiles, bilan | avril à mai 2027 |

## 10. Hypothèses confirmées (12 décembre 2026)

1. Volume max de 150 mm de côté et précision de 0,5 mm : valeurs de départ validées ; à resserrer si les pièces mécaniques visées l'exigent (à rediscuter après la simulation).
2. Budget pris en charge par l'école, avec de la récupération.
3. Caméra : une autre que la webcam actuelle (modèle à choisir). Imprimante 3D accessible.
4. Délai : 12 mois maximum, mais objectif de terminer le plus tôt possible.
5. Cibles prioritaires : pièces mécaniques.

### Précisions du 25 décembre 2026

6. Plus grande pièce : 150 mm.
7. Pièces à numériser : imprimées en 3D, surface mate.
8. Détails fins à restituer : congés, rayon minimal 2 mm.
9. Caméra : 1080p minimum, mise au point verrouillable, modèle à choisir.

## 11. Points encore ouverts

- Modèle de caméra (critères dans `docs/architecture.md` et exigence EP8).
- Couleurs des pièces imprimées : le noir mat et les filaments translucides sont les cas difficiles à tester.
- Accès à l'imprimante 3D (lieu, matériaux disponibles, tolérances) et aux outils de l'école.
