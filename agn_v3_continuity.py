# -*- coding: utf-8 -*-
"""
AGN v3 - partie 1 : correction de la limite de continuite numerique/visuelle.

Modele a memoire "a retention" : H_i = beta*H_{i-1} + theta(d_i)
- beta = 1  -> ancien mode (memoire totale, H_i = H_{i-1}+theta(d_i)), avalanche persistante
- beta = 0  -> mode stable (H_i = theta(d_i)), aucune propagation
- 0 < beta < 1 -> compromis prouve : l'effet d'un chiffre modifie decroit
  GEOMETRIQUEMENT (facteur beta^(i-k)) avec la distance i-k a la position modifiee.
"""
import math
import sys
sys.path.insert(0, "/tmp/agn_work")
from agn import theta, length
from agn_v2 import color_for

def encode_leaky(digit_string: str, beta: float):
    """beta = coefficient de retention de l'ancienne direction (memoire du passe)."""
    digits = [int(c) for c in digit_string]
    x, y = 0.0, 0.0
    H = 0.0
    headings = []
    segments = []  # (x0,y0,x1,y1,color,digit)
    for d in digits:
        H = beta * H + theta(d)
        headings.append(H)
        rad = math.radians(H)
        L = length(d)
        nx, ny = x + L * math.cos(rad), y + L * math.sin(rad)
        segments.append((x, y, nx, ny, color_for(d), d))
        x, y = nx, ny
    return headings, segments

def theoretical_delta(s, s_prime, beta):
    """delta_i = H_i(s) - H_i(s') = sum_{k<=i, d_k!=d'_k} beta^(i-k) * (theta(d_k)-theta(d'_k))
    (formule fermee obtenue par recurrence lineaire + superposition)."""
    digits = [int(c) for c in s]
    digits2 = [int(c) for c in s_prime]
    n = len(digits)
    deltas = [0.0] * n
    for k in range(n):
        if digits[k] != digits2[k]:
            dtheta = theta(digits[k]) - theta(digits2[k])
            for i in range(k, n):
                deltas[i] += (beta ** (i - k)) * dtheta
    return deltas

def verify_lipschitz(s, s_prime, beta):
    H1, _ = encode_leaky(s, beta)
    H2, _ = encode_leaky(s_prime, beta)
    simulated = [a - b for a, b in zip(H1, H2)]
    theoretical = theoretical_delta(s, s_prime, beta)
    max_err = max(abs(a - b) for a, b in zip(simulated, theoretical))
    return simulated, theoretical, max_err

if __name__ == "__main__":
    s1 = "1234569711810"
    s2 = "9234569711810"   # un seul chiffre differe, en position 0

    print("=== Decroissance de l'effet d'un chiffre modifie, selon beta ===")
    for beta in (1.0, 0.6, 0.3, 0.0):
        H1, _ = encode_leaky(s1, beta)
        H2, _ = encode_leaky(s2, beta)
        deltas = [abs(a - b) for a, b in zip(H1, H2)]
        print(f"beta={beta:>4} | deltas (deg) = {[round(d,2) for d in deltas]}")

    print("\n=== Verification formule fermee (theoreme de decroissance) ===")
    for beta in (1.0, 0.8, 0.6, 0.4, 0.2):
        sim, theo, err = verify_lipschitz(s1, s2, beta)
        print(f"beta={beta} -> erreur max entre simulation et formule fermee = {err:.2e}")

    print("\n=== Cas a plusieurs chiffres differents (superposition) ===")
    s3 = "9234569711811"  # differe en position 0 ET en derniere position
    sim, theo, err = verify_lipschitz(s1, s3, 0.6)
    print("deltas simules   :", [round(x,3) for x in sim])
    print("deltas theoriques:", [round(x,3) for x in theo])
    print("erreur max:", f"{err:.2e}")
