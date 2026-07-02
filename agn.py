"""
Alphabet Geometrique Numerique (AGN)
Table des regles, encodeur, decodeur, rendu, et verifications numeriques.
"""
import math
import colorsys
import json
from collections import Counter

# ----------------------------------------------------------------------
# 1. TABLE DES REGLES  T : {0,...,9} -> (angle, longueur, teinte, branchement)
# ----------------------------------------------------------------------
# theta(d) = 36 deg * d   -> bijective sur {0,...,9} (10 valeurs distinctes: 0,36,...,324)
# L(d)     = 1 + d        -> bijective (strictement croissante)
# hue(d)   = 36 deg * d   -> bijective (angle de teinte HSV)
# b(d)     = 1 si d pair, 2 si d impair  (NON injective seule, mais theta/L/hue le sont deja)

def theta(d):
    return 36.0 * d  # degres

def length(d):
    return 1.0 + d

def hue(d):
    return (36.0 * d) % 360.0

def branch(d):
    return 1 if d % 2 == 0 else 2

COLOR_NAMES = {0: "rouge", 1: "rose", 2: "orange", 3: "jaune", 4: "vert",
               5: "vert clair", 6: "cyan", 7: "bleu", 8: "violet", 9: "magenta"}

def table_row(d):
    return {"digit": d, "angle_deg": theta(d), "longueur": length(d),
            "teinte_deg": hue(d), "couleur": COLOR_NAMES[d], "branchement": branch(d)}

RULE_TABLE = [table_row(d) for d in range(10)]

# ----------------------------------------------------------------------
# 2. VERIFICATION D'INJECTIVITE DE LA TABLE T (au niveau symbolique)
# ----------------------------------------------------------------------
def check_table_injective():
    angles = [r["angle_deg"] for r in RULE_TABLE]
    lengths = [r["longueur"] for r in RULE_TABLE]
    hues = [r["teinte_deg"] for r in RULE_TABLE]
    tuples = [(r["angle_deg"], r["longueur"], r["teinte_deg"], r["branchement"]) for r in RULE_TABLE]
    return {
        "angles_uniques": len(set(angles)) == 10,
        "longueurs_uniques": len(set(lengths)) == 10,
        "teintes_uniques": len(set(hues)) == 10,
        "tuples_uniques": len(set(tuples)) == 10,
    }

# ----------------------------------------------------------------------
# 3. ENCODEUR F : chaine de chiffres -> programme symbolique + trajectoire geometrique
# ----------------------------------------------------------------------
def encode(digit_string):
    """Retourne (programme_symbolique, segments) ou:
       - programme_symbolique = liste des tuples (angle,longueur,teinte,branchement) dans l'ordre
       - segments = liste de segments 2D (x0,y0,x1,y1,couleur) pour le rendu, y compris branches secondaires
    """
    digits = [int(c) for c in digit_string]
    program = [ (theta(d), length(d), hue(d), branch(d)) for d in digits ]

    x, y, heading = 0.0, 0.0, 0.0
    segments = []
    for d in digits:
        heading = (heading + theta(d)) % 360.0
        rad = math.radians(heading)
        L = length(d)
        nx, ny = x + L * math.cos(rad), y + L * math.sin(rad)
        col = colorsys.hsv_to_rgb(hue(d) / 360.0, 0.85, 0.85)
        segments.append((x, y, nx, ny, col))
        if branch(d) == 2:
            # branche secondaire : deviation additionnelle, segment plus court, ne modifie pas l'etat principal
            bheading = math.radians((heading + theta(d) / 2.0 + 15.0) % 360.0)
            bx, by = x + 0.6 * L * math.cos(bheading), y + 0.6 * L * math.sin(bheading)
            segments.append((x, y, bx, by, col))
        x, y = nx, ny
    return program, segments

# ----------------------------------------------------------------------
# 4. DECODEUR D = T^-1 applique terme a terme sur le programme symbolique
# ----------------------------------------------------------------------
INVERSE_TABLE = {theta(d): d for d in range(10)}  # angle -> digit (bijection)

def decode(program):
    digits = []
    for (a, L, h, b) in program:
        d = INVERSE_TABLE[a]
        digits.append(d)
    return "".join(str(d) for d in digits)

# ----------------------------------------------------------------------
# 5. TESTS D'INJECTIVITE / REVERSIBILITE (empiriques, sur exemples)
# ----------------------------------------------------------------------
def roundtrip_test(s):
    prog, _ = encode(s)
    rec = decode(prog)
    return rec == s

def injectivity_test(strings):
    seen = {}
    collisions = []
    for s in strings:
        prog, _ = encode(s)
        key = tuple(prog)
        if key in seen and seen[key] != s:
            collisions.append((s, seen[key]))
        seen[key] = s
    return collisions

if __name__ == "__main__":
    series = "1234569711810"

    print("=== Table des regles ===")
    for r in RULE_TABLE:
        print(r)

    print("\n=== Verification injectivite de la table T ===")
    print(check_table_injective())

    print("\n=== Encodage de la serie ===")
    prog, segs = encode(series)
    print("Programme symbolique:", prog)

    print("\n=== Decodage (reversibilite) ===")
    rec = decode(prog)
    print("Chaine reconstruite :", rec)
    print("Identique a l'original :", rec == series)

    print("\n=== Test d'injectivite sur un lot de series ===")
    test_set = [series, "9876543120", "3141592653589", "1234569711810", "0000000000",
                "9999999999", "1111111111", "123456789", "987654321", "1234567890",
                "2234569711810", "1234569711811"]
    collisions = injectivity_test(test_set)
    print("Collisions detectees :", collisions)
    print("Tous les roundtrips OK :", all(roundtrip_test(s) for s in set(test_set)))

    # sauvegarde json pour reutilisation dans le rapport
    with open("agn_results.json", "w", encoding="utf-8") as f:
        json.dump({
            "table": RULE_TABLE,
            "table_injective_checks": check_table_injective(),
            "series": series,
            "programme": prog,
            "decoded": rec,
            "roundtrip_ok": rec == series,
            "collisions": collisions,
        }, f, ensure_ascii=False, indent=2)
