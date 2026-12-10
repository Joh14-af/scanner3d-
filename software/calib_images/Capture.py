import cv2, glob
import numpy as np

COINS = (9, 6)        # coins intérieurs (colonnes, lignes)
CASE_MM = 25.0        # côté d'une case en mm : à adapter à ta mesure

# Points 3D du damier dans son propre repère (plan Z = 0)
objp = np.zeros((COINS[0] * COINS[1], 3), np.float32)
objp[:, :2] = np.mgrid[0:COINS[0], 0:COINS[1]].T.reshape(-1, 2) * CASE_MM

pts_obj, pts_img = [], []
criteres = (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 30, 0.001)

for chemin in sorted(glob.glob("calib_images/*.png")):
    img = cv2.imread(chemin)
    gris = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    trouve, coins = cv2.findChessboardCorners(gris, COINS)
    if trouve:
        coins = cv2.cornerSubPix(gris, coins, (11, 11), (-1, -1), criteres)
        pts_obj.append(objp)
        pts_img.append(coins)
        print("OK    ", chemin)
    else:
        print("ignorée", chemin)

print(f"\n{len(pts_obj)} images utilisables")
if len(pts_obj) < 10:
    raise SystemExit("Pas assez d'images valides : reprends des photos.")

taille = gris.shape[::-1]
erreur_rms, K, dist, rvecs, tvecs = cv2.calibrateCamera(
    pts_obj, pts_img, taille, None, None)

print("\nErreur RMS de reprojection (pixels) :", round(erreur_rms, 3))
print("Matrice intrinsèque K :\n", K)
print("Coefficients de distorsion :\n", dist.ravel())

np.savez("calibration_camera.npz", K=K, dist=dist, taille=taille, rms=erreur_rms)