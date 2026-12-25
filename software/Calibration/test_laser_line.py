"""Test sur images synthetiques : precision sub-pixel vs bruit et largeur.
Lancer : python tests/test_laser_line.py   (depuis la racine du depot)
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "software", "calibration"))
import numpy as np
from laser_line import detecter_ligne


def image_synthetique(H=720, W=1280, sigma_laser=2.0, bruit=3.0, amplitude=150,
                      fond=30, graine=0, courbe=True):
    rng = np.random.default_rng(graine)
    u = np.arange(W)
    v0 = H / 2 + (60 * np.sin(2 * np.pi * u / W * 1.5) if courbe else 0) + 0.37 * 0
    v = np.arange(H)[:, None]
    I = fond + amplitude * np.exp(-0.5 * ((v - v0[None, :]) / sigma_laser) ** 2)
    I = I + rng.normal(0, bruit, I.shape)
    I = np.clip(np.round(I), 0, 255)            # quantification 8 bits
    return I.astype(np.float32), v0


def main():
    print(f"{'bruit':>6} {'sigma_laser':>11} {'amp':>5} | {'RMS (px)':>9} {'biais (px)':>10} {'detect.':>8}")
    ok_global = True
    for sigma_l in (1.0, 2.0, 3.0):
        for bruit in (1.0, 3.0, 8.0):
            for amp in (150, 60):
                img, vrai = image_synthetique(sigma_laser=sigma_l, bruit=bruit, amplitude=amp)
                pos, _ = detecter_ligne(img, canal="gris", seuil=15, fenetre=int(4 * sigma_l) + 1)
                m = ~np.isnan(pos)
                err = pos[m] - vrai[m]
                rms = np.sqrt(np.mean(err ** 2))
                print(f"{bruit:6.1f} {sigma_l:11.1f} {amp:5d} | {rms:9.3f} {err.mean():10.3f} {m.mean()*100:7.1f}%")
                if bruit <= 3 and amp == 150 and (rms > 0.15 or m.mean() < 0.99):
                    ok_global = False
    print("\nTEST", "OK" if ok_global else "ECHEC")
    return 0 if ok_global else 1


if __name__ == "__main__":
    raise SystemExit(main())
