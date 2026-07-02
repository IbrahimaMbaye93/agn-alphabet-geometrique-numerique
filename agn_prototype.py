# -*- coding: utf-8 -*-
import sys, hashlib
sys.path.insert(0, "/tmp/agn_work")
from agn import encode, decode

def canonicalize(identifier: str):
    if identifier.isdigit():
        return identifier, "direct"
    h = hashlib.sha256(identifier.encode("utf-8")).hexdigest()
    n = int(h, 16)
    digits = str(n)[:16]
    return digits, "hash16"

def generate_signature(identifier: str, out_png: str):
    digits, mode = canonicalize(identifier)
    program, segments = encode(digits)
    decoded = decode(program)
    roundtrip_ok = (decoded == digits)

    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(figsize=(6, 6))
    fig.patch.set_alpha(0.0)
    for i, (x0, y0, x1, y1, col) in enumerate(segments):
        lw = 3.2 if i % 2 == 0 else 1.8
        ax.plot([x0, x1], [y0, y1], color=col, linewidth=lw, solid_capstyle="round")
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title(f"AGN - {identifier}", fontsize=10)
    plt.tight_layout()
    plt.savefig(out_png, dpi=200, transparent=True)
    plt.close(fig)

    return {
        "identifiant": identifier,
        "mode": mode,
        "chaine_canonique": digits,
        "decodage": decoded,
        "roundtrip_ok": roundtrip_ok,
        "reversible_vers_identifiant_original": (mode == "direct" and roundtrip_ok),
        "figure": out_png,
    }

if __name__ == "__main__":
    examples = sys.argv[1:] or ["48213590", "bouyimbaye@gmail.com", "CMD-2026-00842"]
    for idx, ident in enumerate(examples):
        out = f"/tmp/agn_work/proto_{idx}.png"
        rep = generate_signature(ident, out)
        print(rep)
