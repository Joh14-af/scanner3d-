# Cahier des charges : scanner 3D à ligne laser et plateau tournant

Version 0.1, 11 décembre 2026
Statut : à valider (les valeurs marquées **[à confirmer]** sont des propositions de départ)

## 1. Contexte et objectif

Projet d'ingénierie visant à concevoir, construire et valider un scanner 3D à bas coût, capable de numériser de petits objets sous forme de nuage de points, puis de maillage (STL).

Objectifs pédagogiques et techniques :
- maîtriser toute la chaîne : optique, mécanique, électronique, firmware, calibration, traitement 3D ;
- mesurer et documenter la **précision réelle** de l'appareil, pas seulement la précision théorique ;
- produire un dépôt GitHub documenté, reproductible par un tiers.

## 2. Périmètre

**Inclus**
- scanner de bureau à ligne laser, caméra fixe et plateau tournant motorisé ;
- logiciel de capture, de calibration et de reconstruction (Python) ;
- export du résultat en nuage de points (PLY) et en maillage (STL) ;
- procédure de calibration et protocole de validation.

**Exclus (version 1)**
- scan d'objets de plus de 15 cm ;
- surfaces transparentes ou très brillantes sans traitement préalable ;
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
| EP1 | Volume de l'objet | max. 150 x 150 x 150 mm **[à confirmer]** | Essai sur un objet aux dimensions limites |
| EP2 | Justesse | écart sur le diamètre d'une sphère étalon ≤ 0,5 mm **[à confirmer]** | Sphère de diamètre connu, ajustement par moindres carrés |
| EP3 | Bruit | écart-type de l'ajustement de la sphère ≤ 0,3 mm **[à confirmer]** | Idem |
| EP4 | Répétabilité | écart entre 10 scans successifs ≤ 0,3 mm **[à confirmer]** | Comparaison nuage à nuage (CloudCompare) |
| EP5 | Durée d'un scan | ≤ 10 minutes pour 200 à 400 profils | Chronométrage |
| EP6 | Résolution angulaire | ≤ 1,8° par pas (réglable jusqu'à 0,5°) | Contrôle du firmware |
| EP7 | Surfaces | objets mats (matité artificielle autorisée) | Essais sur plusieurs matériaux |

## 5. Contraintes

| Contrainte | Valeur |
|---|---|
| Budget plafond | **80 €** (hors outillage déjà possédé) **[à confirmer]** |
| Délai | environ 5 mois, soit une fin de projet mi-mai 2027 |
| Temps disponible | quelques heures par semaine, rythme étudiant |
| Fabrication | pièces imprimées en 3D (école ou fablab) et découpe simple |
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

## 10. Hypothèses à confirmer

1. Volume max de 150 mm de côté et précision de 0,5 mm suffisent pour tes usages (sinon on adapte la géométrie et la caméra).
2. Budget plafond de 80 € (récupération incluse ou non ?).
3. Caméra retenue : webcam actuelle ou autre ; accès ou non à une imprimante 3D.
4. Contrainte de délai éventuelle (rendu à l'école, stage, soutenance).
5. Objets visés en priorité (pièces mécaniques mates, objets décoratifs, pièces de véhicule léger).
