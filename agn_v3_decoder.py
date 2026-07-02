# -*- coding: utf-8 -*-
"""
AGN v3 - partie 2 : prototype de decodeur d'IMAGE en conditions idealisees
(image propre, non tournee, non bruitee - rendue par nos soins, sans antialiasing).

Objectif : montrer ce que "lever partiellement" la limite de reversibilite-image
implique reellement : un pipeline de vision (composantes connexes, PCA, chainage,
double-verification couleur+angle, chiffre de controle) - pas une preuve, un systeme
d'ingenierie avec marges de securite explicites, a la maniere d'un code-barres.
"""
import math
import numpy as np
import cv2
import sys
sys.path.insert(0, "/tmp/agn_work")
from agn import theta, length
from agn_v2 import color_for, append_checksum, verify_checksum, COLORBLIND_PALETTE
from agn_v3_continuity import encode_leaky

# ---------------------------------------------------------------
# 1. Rendu "propre" pour la decodabilite (pas d'antialiasing, capstyle butt)
# ---------------------------------------------------------------
def render_clean(digit_string, beta, out_png, scale=40.0, margin=20, linewidth=6):
    _, segs = encode_leaky(digit_string, beta)
    xs = [p for seg in segs for p in (seg[0], seg[2])]
    ys = [p for seg in segs for p in (seg[1], seg[3])]
    minx, maxx, miny, maxy = min(xs), max(xs), min(ys), max(ys)
    W = int((maxx - minx) * scale) + 2 * margin
    H = int((maxy - miny) * scale) + 2 * margin

    img = np.full((H, W, 3), 255, dtype=np.uint8)  # fond blanc

    def to_px(x, y):
        px = int(round((x - minx) * scale)) + margin
        py = int(round((y - miny) * scale)) + margin
        return px, py

    for (x0, y0, x1, y1, hexcolor, d) in segs:
        p0 = to_px(x0, y0)
        p1 = to_px(x1, y1)
        bgr = tuple(int(hexcolor[i:i+2], 16) for i in (5, 3, 1))  # hex '#RRGGBB' -> (B,G,R)
        cv2.line(img, p0, p1, bgr, thickness=linewidth, lineType=cv2.LINE_4)  # LINE_4 = pas d'antialiasing

    cv2.imwrite(out_png, img)
    origin_px = to_px(0.0, 0.0)
    return origin_px, (minx, miny, scale, margin)

# ---------------------------------------------------------------
# 2. Decodeur : image -> chaine de chiffres
# ---------------------------------------------------------------
def hex_to_bgr(hexcolor):
    return tuple(int(hexcolor[i:i+2], 16) for i in (5, 3, 1))

def decode_image(png_path, origin_px, beta, n_digits_expected):
    img = cv2.imread(png_path)
    used = np.zeros(img.shape[:2], dtype=bool)

    # Composantes connexes par couleur de la palette
    components = []  # (color_digit_guess, pts, area)
    for d, hexcolor in COLORBLIND_PALETTE.items():
        bgr = np.array(hex_to_bgr(hexcolor))
        mask = np.all(np.abs(img.astype(int) - bgr.astype(int)) <= 10, axis=-1).astype(np.uint8)
        n_labels, labels = cv2.connectedComponents(mask, connectivity=8)
        for lbl in range(1, n_labels):
            pts = np.column_stack(np.where(labels == lbl))  # (row=y, col=x)
            if len(pts) < 5:
                continue
            components.append({"color_digit": d, "pts": pts[:, [1, 0]]})  # -> (x,y)

    # Extremites de chaque composante par PCA (direction principale)
    for comp in components:
        pts = comp["pts"].astype(float)
        mean = pts.mean(axis=0)
        centered = pts - mean
        cov = centered.T @ centered
        eigvals, eigvecs = np.linalg.eigh(cov)
        main_axis = eigvecs[:, np.argmax(eigvals)]
        proj = centered @ main_axis
        p_min = pts[np.argmin(proj)]
        p_max = pts[np.argmax(proj)]
        comp["endpoints"] = (p_min, p_max)

    # Chainage : partir de l'origine, trouver a chaque etape la composante non utilisee
    # dont une extremite est la plus proche du point courant. On conserve le sens de
    # parcours reel (point proche -> point loin), indispensable pour un angle correct.
    current = np.array(origin_px, dtype=float)
    remaining = list(range(len(components)))
    ordered = []  # liste de (indice_composante, point_depart, point_arrivee) dans l'ordre de parcours
    tol = 25  # tolerance en pixels
    for _ in range(n_digits_expected):
        best_i, best_d, best_start, best_far = None, None, None, None
        for i in remaining:
            p_min, p_max = components[i]["endpoints"]
            d0 = np.linalg.norm(p_min - current)
            d1 = np.linalg.norm(p_max - current)
            if d0 < tol and (best_d is None or d0 < best_d):
                best_i, best_d, best_start, best_far = i, d0, p_min, p_max
            if d1 < tol and (best_d is None or d1 < best_d):
                best_i, best_d, best_start, best_far = i, d1, p_max, p_min
        if best_i is None:
            break
        ordered.append((best_i, best_start, best_far))
        remaining.remove(best_i)
        current = best_far

    # Decodage segment par segment : couleur + inversion de l'angle (cross-check)
    decoded_digits = []
    confidences = []
    H_prev = 0.0
    for i, p_start, p_end in ordered:
        comp = components[i]
        vec = p_end - p_start  # sens reel de parcours (pas l'ordre arbitraire de la PCA)
        angle_img = math.degrees(math.atan2(vec[1], vec[0])) % 360.0
        # inversion : H_i = beta*H_prev + theta(d) => theta(d) = H_i - beta*H_prev
        theta_est = (angle_img - beta * H_prev) % 360.0
        digit_from_angle = min(range(10), key=lambda dd: abs(((theta(dd) - theta_est + 180) % 360) - 180))
        digit_from_color = comp["color_digit"]
        agree = (digit_from_angle == digit_from_color)
        decoded_digits.append(digit_from_color if agree else digit_from_angle)
        confidences.append(agree)
        H_prev = beta * H_prev + theta(decoded_digits[-1])

    decoded_string = "".join(str(d) for d in decoded_digits)
    return decoded_string, confidences

if __name__ == "__main__":
    payload = "3581462"
    with_check = append_checksum(payload)
    beta = 0.6
    print("Chaine a encoder (avec chiffre de controle) :", with_check)

    origin_px, calib = render_clean(with_check, beta, "decoder_test.png")
    print("Image rendue : decoder_test.png, origine pixel =", origin_px)

    decoded, confidences = decode_image("decoder_test.png", origin_px, beta, len(with_check))
    print("Chaine decodee depuis l'image :", decoded)
    print("Accord couleur/angle par segment :", confidences)

    payload_dec, ok = verify_checksum(decoded)
    print("Chiffre de controle valide :", ok)
    print("Charge utile decodee :", payload_dec, "== originale :", payload_dec == payload)
