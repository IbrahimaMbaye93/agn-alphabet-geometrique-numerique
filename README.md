# Alphabet Géométrique Numérique (AGN)

**Auteur : Ibrahima MBAYE 93 — 2026**

Un système qui transforme une suite de chiffres en figure géométrique unique et vérifiable, avec injectivité et réversibilité démontrées, un compromis débit-distorsion quantifié, un théorème de continuité prouvé, et un prototype de décodage optique calibré.

## Contenu du projet

| Fichier | Description |
|---|---|
| `AGN_Table_Regles_Preuves.docx` | Rapport technique complet : table de règles, démonstrations, analyse débit-distorsion, applications, limites et corrections. |
| `Article_AGN_Vulgarisation.md` | Version accessible au grand public, sans jargon mathématique. |
| `agn.py` | Table de règles, encodeur/décodeur de base. |
| `agn_v2.py` | Corrections : sécurité paramétrable, chiffre de contrôle, palette accessible, codeur de Huffman. |
| `agn_v3_continuity.py` | Modèle de continuité prouvé (mémoire à rétention β). |
| `agn_v3_decoder.py` | Prototype de décodage d'image (composantes connexes, PCA, chaînage, double vérification). |
| `agn_prototype.py` | Génération de signature à partir d'un identifiant réel (numérique ou haché). |
| `demo_agn.html` | Démo interactive autonome (ouvrir dans un navigateur, aucune installation requise). |
| `LICENSE` | Licence MIT pour le code source. |
| `NOTICE_CC-BY.md` | Licence Creative Commons Attribution 4.0 pour les documents et figures. |
| `CITATION.cff` | Métadonnées de citation académique. |

## Comment publier ce travail en gardant votre signature dessus

**1. Horodater et rendre citable (recommandé en premier).**
Déposez ce dossier (documents + code) sur [Zenodo](https://zenodo.org/) (gratuit, ouvert à tous, génère un DOI immédiatement) et/ou sur [HAL](https://hal.science/) (archive ouverte française, reconnue académiquement). Cela crée une preuve publique, datée, avec votre nom comme auteur — utile à la fois pour la reconnaissance et pour empêcher quelqu'un d'autre de revendiquer l'idée plus tard (publication défensive).

**2. Publier le code.**
Créez un dépôt public (GitHub, GitLab, ou Codeberg) sous votre nom, avec ces fichiers, le `LICENSE` (MIT) et le `CITATION.cff` déjà inclus. Les autres pourront réutiliser et améliorer le code, à condition de vous créditer.

**3. Diffuser la version grand public.**
Publiez `Article_AGN_Vulgarisation.md` sur une plateforme d'audience (Medium, LinkedIn, Substack, un blog personnel). Terminez toujours par la mention d'attribution et un lien vers le dépôt technique (Zenodo/GitHub) pour que la version simple renvoie vers la version prouvée.

**4. Partager la démo interactive.**
Hébergez `demo_agn.html` gratuitement (GitHub Pages, Netlify, Vercel — toutes ont un plan gratuit) pour que le public puisse essayer le système avec ses propres nombres. C'est souvent ce qui fait circuler une idée bien plus qu'un article.

**5. (Optionnel) Marque.**
Si vous comptez en faire un produit, envisagez de déposer le nom du projet comme marque (à l'INPI si vous êtes en France, ou l'équivalent local) — distinct du droit d'auteur, cela protège le nom commercial plutôt que le contenu.

## Licences

- Code source : licence **MIT** (voir `LICENSE`).
- Documents, article, figures : licence **CC BY 4.0** (voir `NOTICE_CC-BY.md`).

Toute réutilisation doit mentionner : *"D'après l'Alphabet Géométrique Numérique (AGN), © Ibrahima MBAYE 93, 2026."*
