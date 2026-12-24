#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Simulation de triangulation : scanner à ligne laser + plateau tournant.

Géométrie (repère caméra : x à droite, y vers le bas, z vers l'avant ; centre optique en 0) :
  - la caméra regarde horizontalement ; l'axe du plateau est vertical, au point A = (0, 0, D) ;
  - le plan laser est vertical et contient l'axe ; vu de dessus, il fait l'angle alpha avec
    l'axe optique de la caméra ; la source laser est du côté caméra, à la distance L de l'axe ;
  - la ligne laser est détectée ligne par ligne (v exact), avec un bruit sub-pixel sigma_u sur u.

Le script réalise :
  1. la sensibilité analytique de la profondeur (sigma_s) selon alpha, D, focale ;
  2. la validation de cette formule par Monte-Carlo (triangulation 3D complète) ;
  3. une simulation de scan d'une sphère étalon, avec des erreurs de calibration injectées une par une,
     pour obtenir un budget d'erreur et les tolérances de calibration nécessaires ;
  4. la distance minimale caméra-axe pour que l'objet tienne dans l'image.

Usage : python triangulation_sim.py [--sortie dossier] [--taille 150] [--sigma 0.2]
Dépendances : numpy, matplotlib.
"""
import argparse
import math
import os

import numpy as np

# Caméras candidates : (largeur px, hauteur px, champ horizontal en degrés)
CAMERAS = {
    "Webcam 720p, 65°": (1280, 720, 65.0),
    "USB 1080p, 65°": (1920, 1080, 65.0),
    "USB 5 Mpx, 65°": (2592, 1944, 65.0),
}


def focale_px(largeur, fov_deg):
    return (largeur / 2) / math.tan(math.radians(fov_deg) / 2)


# ---------------------------------------------------------------- 1. formule analytique
def sigma_profondeur(D, alpha_deg, f, sigma_u, s=0.0):
    """Écart-type (mm) de la position le long de la ligne laser pour un bruit sigma_u (px)
    sur la détection, au point s (mm) mesuré à partir de l'axe (s < 0 : côté caméra)."""
    a = math.radians(alpha_deg)
    return (D + s * math.cos(a)) ** 2 / (f * D * math.sin(a)) * sigma_u


# ---------------------------------------------------------------- 2. modèle 3D
def projeter(X, f):
    return f * X[..., 0] / X[..., 2], f * X[..., 1] / X[..., 2]


def trianguler(u, v, f, D, alpha_deg, p=0.0):
    """Intersection rayon-plan laser. Plan : n.X = -D sin(alpha) + p (p : décalage du plan)."""
    a = math.radians(alpha_deg)
    n = np.array([math.cos(a), 0.0, -math.sin(a)])
    d0 = -D * math.sin(a) + p
    r = np.stack([u / f, v / f, np.ones_like(u)], axis=-1)
    t = d0 / (r @ n)
    return r * t[..., None]


def profil_vrai(Rs, D, alpha_deg, L, cos_min=0.2, n_pts=720):
    """Points de la sphère (rayon Rs, centrée sur l'axe) éclairés par le laser ET vus par la caméra."""
    a = math.radians(alpha_deg)
    d = np.array([math.sin(a), 0.0, math.cos(a)])
    ey = np.array([0.0, 1.0, 0.0])
    A = np.array([0.0, 0.0, D])
    Q = A - L * d  # source laser
    phi = np.linspace(0, 2 * np.pi, n_pts, endpoint=False)
    P = A + Rs * (np.cos(phi)[:, None] * d + np.sin(phi)[:, None] * ey)
    nh = (P - A) / Rs
    vc, vl = -P, Q - P
    cos_cam = (nh * vc).sum(1) / np.linalg.norm(vc, axis=1)
    cos_las = (nh * vl).sum(1) / np.linalg.norm(vl, axis=1)
    return P[(cos_cam > cos_min) & (cos_las > cos_min)]


def reconstruire(P, f, D_r, alpha_r, f_r, sigma_u, rng, delta_a=0.0, p_r=0.0):
    """Reconstruction avec des paramètres éventuellement erronés (D_r, alpha_r, f_r, delta_a, p_r).
    Renvoie les coordonnées (s, w, y) dans le repère plateau supposé."""
    u, v = projeter(P, f)
    u = u + rng.normal(0.0, sigma_u, size=u.shape)
    X = trianguler(u, v, f_r, D_r, alpha_r, p_r)
    a = math.radians(alpha_r)
    d = np.array([math.sin(a), 0.0, math.cos(a)])
    n = np.array([math.cos(a), 0.0, -math.sin(a)])
    A2 = np.array([0.0, 0.0, D_r]) + delta_a * d
    rel = X - A2
    return rel @ d, rel @ n, rel[:, 1]


def nuage_sphere(Rs, D, alpha, f, L, sigma_u, rng, n_theta=360, **erreurs):
    """Nuage reconstruit d'une sphère : un profil par angle du plateau (bruit indépendant)."""
    P = profil_vrai(Rs, D, alpha, L)
    f_r = f * (1 + erreurs.get("df_rel", 0.0))
    D_r = D + erreurs.get("dD", 0.0)
    alpha_r = alpha + erreurs.get("dalpha", 0.0)
    pts = []
    for th in np.linspace(0, 2 * np.pi, n_theta, endpoint=False):
        s, w, y = reconstruire(P, f, D_r, alpha_r, f_r, sigma_u, rng,
                               delta_a=erreurs.get("da", 0.0), p_r=erreurs.get("dp", 0.0))
        c, sn = math.cos(th), math.sin(th)
        pts.append(np.stack([s * c - w * sn, y, s * sn + w * c], axis=1))
    return np.vstack(pts)


def ajuster_sphere(pts, iterations=8):
    """Ajustement de sphère : solution algébrique puis affinage de Gauss-Newton (distance géométrique)."""
    A = np.c_[2 * pts, np.ones(len(pts))]
    sol = np.linalg.lstsq(A, (pts ** 2).sum(1), rcond=None)[0]
    c, r = sol[:3], math.sqrt(sol[3] + sol[:3] @ sol[:3])
    for _ in range(iterations):
        diff = pts - c
        dist = np.linalg.norm(diff, axis=1)
        J = np.c_[-diff / dist[:, None], -np.ones(len(pts))]
        delta = np.linalg.lstsq(J, -(dist - r), rcond=None)[0]
        c, r = c + delta[:3], r + delta[3]
    res = np.linalg.norm(pts - c, axis=1) - r
    return c, r, res.std()


# ---------------------------------------------------------------- 3. géométrie de cadrage
def distance_minimale(f, hauteur_px, taille, alpha_deg, marge=1.15):
    """Distance caméra-axe minimale pour que la ligne laser (hauteur = taille) tienne dans l'image,
    y compris pour les points du côté caméra (jusqu'à la demi-diagonale de l'objet)."""
    R = taille * math.sqrt(2) / 2
    z_min = taille * marge * f / hauteur_px
    return z_min + R * math.cos(math.radians(alpha_deg))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sortie", default="resultats_simulation")
    ap.add_argument("--taille", type=float, default=150.0, help="côté du cube englobant l'objet (mm)")
    ap.add_argument("--sigma", type=float, default=0.2, help="bruit de détection sub-pixel (px)")
    ap.add_argument("--rayon_sphere", type=float, default=25.0, help="rayon de la sphère étalon (mm)")
    ap.add_argument("--graine", type=int, default=0)
    a = ap.parse_args()
    os.makedirs(a.sortie, exist_ok=True)
    rng = np.random.default_rng(a.graine)

    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    # ---- 1. sensibilité analytique
    print("=" * 78)
    print(f"1. SENSIBILITÉ EN PROFONDEUR : écart-type (mm) pour sigma_u = {a.sigma} px, au centre de l'objet")
    print("=" * 78)
    angles = [20, 25, 30, 35, 40, 45, 50]
    for nom, (W, H, fov) in CAMERAS.items():
        f = focale_px(W, fov)
        print(f"\n{nom} (f = {f:.0f} px)")
        print("  D (mm) |" + "".join(f"  α={x:>2}°" for x in angles))
        for D in (250, 300, 350, 400):
            print(f"  {D:>6} |" + "".join(f"  {sigma_profondeur(D, x, f, a.sigma):5.3f}" for x in angles))

    fig, axes = plt.subplots(1, 2, figsize=(11, 4.2), sharey=True)
    for ax, D in zip(axes, (300, 400)):
        al = np.linspace(15, 60, 100)
        for nom, (W, H, fov) in CAMERAS.items():
            f = focale_px(W, fov)
            ax.plot(al, [sigma_profondeur(D, x, f, a.sigma) for x in al], label=nom)
        ax.axhline(0.1, color="grey", ls="--", lw=0.8)
        ax.set_title(f"Distance caméra-axe D = {D} mm")
        ax.set_xlabel("Angle α caméra / plan laser (°)")
        ax.grid(alpha=0.3)
    axes[0].set_ylabel(f"Écart-type en profondeur (mm), σu = {a.sigma} px")
    axes[0].set_yscale("log")
    axes[0].legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(os.path.join(a.sortie, "fig1_sensibilite_profondeur.png"), dpi=160)

    # ---- 2. validation Monte-Carlo de la formule
    print("\n" + "=" * 78)
    print("2. VALIDATION MONTE-CARLO de la formule (triangulation 3D complète, 20 000 tirages)")
    print("=" * 78)
    W, H, fov = CAMERAS["USB 1080p, 65°"]
    f = focale_px(W, fov)
    D, alpha = 350.0, 30.0
    al = math.radians(alpha)
    d = np.array([math.sin(al), 0.0, math.cos(al)])
    print(f"Caméra USB 1080p, D = {D:.0f} mm, α = {alpha:.0f}°, σu = {a.sigma} px")
    print("  s (mm)   σ analytique (mm)   σ Monte-Carlo (mm)")
    for s in (-75.0, 0.0, 75.0):
        P = np.array([0, 0, D]) + s * d
        u0, v0 = projeter(P[None, :], f)
        u = u0[0] + rng.normal(0, a.sigma, 20000)
        X = trianguler(u, np.full(20000, v0[0]), f, D, alpha)
        sm = ((X - np.array([0, 0, D])) @ d).std()
        print(f"  {s:>6.0f}   {sigma_profondeur(D, alpha, f, a.sigma, s):>16.4f}   {sm:>16.4f}")

    # ---- 3. sphère étalon : bruit et erreurs de calibration
    print("\n" + "=" * 78)
    print(f"3. SPHÈRE ÉTALON (rayon {a.rayon_sphere:g} mm, 360 profils) : budget d'erreur")
    print("=" * 78)
    Rs, L = a.rayon_sphere, 350.0
    print(f"Caméra USB 1080p, D = {D:.0f} mm, α = {alpha:.0f}°, source laser à {L:.0f} mm de l'axe\n")
    print("a) Bruit de détection seul (aucune erreur de calibration)")
    print("   σu (px)   Δdiamètre (mm)   résidu RMS (mm)")
    for su in (0.05, 0.1, 0.2, 0.5, 1.0):
        pts = nuage_sphere(Rs, D, alpha, f, L, su, rng)
        c, r, rms = ajuster_sphere(pts)
        print(f"   {su:>6.2f}   {2 * (r - Rs):>14.4f}   {rms:>14.4f}")

    print("\nb) Erreurs de calibration injectées une par une (sans bruit) : effet sur la sphère")
    scenarios = [
        ("Angle α mal estimé", "dalpha", 0.5, "°"),
        ("Distance D mal estimée", "dD", 1.0, "mm"),
        ("Focale mal estimée", "df_rel", 0.01, "(1 %)"),
        ("Axe décalé dans le plan laser", "da", 0.5, "mm"),
        ("Plan laser décalé de l'axe", "dp", 0.5, "mm"),
    ]
    print(f"   {'Erreur injectée':<32}{'valeur':>9}  {'Δdiamètre':>10}  {'résidu RMS':>11}  {'tolérance pour |Δ| ≤ 0,1 mm*':>30}")
    budget = []
    for nom, cle, val, unite in scenarios:
        pts = nuage_sphere(Rs, D, alpha, f, L, 0.0, rng, **{cle: val})
        c, r, rms = ajuster_sphere(pts)
        dd = 2 * (r - Rs)
        pts2 = nuage_sphere(Rs, D, alpha, f, L, 0.0, rng, **{cle: -val})
        _, r2, rms2 = ajuster_sphere(pts2)
        eff = max(abs(dd), abs(2 * (r2 - Rs)), rms, rms2)
        tol = val * 0.1 / eff if eff > 1e-9 else float("inf")
        fmt = f"{tol:.3g}" if cle != "df_rel" else f"{tol * 100:.2g} %"
        print(f"   {nom:<32}{val:>7g}{unite:<2}  {dd:>+10.4f}  {rms:>11.4f}  {fmt + (' ' + unite if cle != 'df_rel' else ''):>30}")
        budget.append((nom, abs(dd), rms))
    print("   * extrapolation linéaire à partir de l'effet le plus grand (diamètre ou résidu) pour ± la valeur injectée.")

    fig, ax = plt.subplots(figsize=(8, 3.8))
    noms = [b[0] for b in budget]
    x = np.arange(len(noms))
    ax.bar(x - 0.2, [b[1] for b in budget], 0.4, label="|Δ diamètre|")
    ax.bar(x + 0.2, [b[2] for b in budget], 0.4, label="résidu RMS (épaisseur de coque)")
    ax.set_xticks(x)
    ax.set_xticklabels([n.replace(" ", "\n", 2) for n in noms], fontsize=7)
    ax.set_ylabel("mm")
    ax.set_title(f"Effet d'une erreur de calibration (α ±0,5°, D ±1 mm, f ±1 %, axe ±0,5 mm, plan ±0,5 mm)", fontsize=8)
    ax.legend(fontsize=8)
    ax.grid(axis="y", alpha=0.3)
    fig.tight_layout()
    fig.savefig(os.path.join(a.sortie, "fig2_budget_erreur.png"), dpi=160)

    # ---- 4. cadrage
    print("\n" + "=" * 78)
    print(f"4. CADRAGE pour un objet de {a.taille:g} mm de côté (marge 15 %, α = 30°)")
    print("=" * 78)
    print(f"{'Caméra':<22}{'f (px)':>8}{'D min (mm)':>12}{'mm/px à D min':>15}{'σ prof. à D min (mm)':>24}")
    for nom, (W, H, fov) in CAMERAS.items():
        f = focale_px(W, fov)
        Dm = distance_minimale(f, H, a.taille, 30.0)
        print(f"{nom:<22}{f:>8.0f}{Dm:>12.0f}{Dm / f:>15.3f}{sigma_profondeur(Dm, 30, f, a.sigma):>24.3f}")

    print("\nTemps de scan indicatif (hypothèse : 0,6 s par profil = déplacement + stabilisation + capture)")
    R = a.taille * math.sqrt(2) / 2
    print("  pas (°)   profils   écart entre profils au rayon max (mm)   durée (min)")
    for pas in (0.5, 1.0, 1.8, 3.0):
        N = int(round(360 / pas))
        print(f"  {pas:>6.1f}   {N:>7}   {2 * math.pi * R / N:>34.2f}   {N * 0.6 / 60:>11.1f}")
    print(f"\nFigures enregistrées dans : {os.path.abspath(a.sortie)}")


if __name__ == "__main__":
    main()
