# McpPrez

**Connecter les LLM à l’Insee — une étude de cas sur MCP** · *Connecting LLMs to Insee — a case study on MCP*
21 slides, une heure, pour un public de data scientists. Français et anglais, avec un bouton **FR / EN** dans la présentation.

## Le fil de la présentation

| Slides | Étape |
|---|---|
| 2 – 3 | MCP en une slide (des outils devant les données), puis l’histoire en six étapes, de mars à novembre 2026 |
| 4 – 5 | **McpDiffusion** : le premier POC, et ce qu’il a appris |
| 6 – 8 | la découpe en trois briques, le retrait d’insee.fr, **McpRmes** et **McpMelodi** |
| 9 – 12 | la passerelle : l’idée (**mcpgateway**), deux passerelles (publique, interne), **MCPortal** en Rust, les essais de modèles de décision |
| 13 – 14 | **McpSquelette** : le socle commun, puis empaqueter et livrer |
| 15 – 16 | les prototypes : **insee-viz-mcp** (MCP App) et **mcp_skills** |
| 17 – 20 | publier : ce que l’ouverture permet, le travail avec un agent, l’audit des bases |
| 21 | le portefeuille |

## Ce qu’il y a dans le dépôt

| Fichier | Rôle |
|---|---|
| `slides.fr.md` | **la présentation en français** — c’est ici qu’on écrit |
| `slides.en.md` | la même, en anglais, slide pour slide |
| `theme/deck.css` | couleurs, typographie, grilles, bascule de langue |
| `theme/fonts/` | Newsreader + IBM Plex Sans/Mono, embarquées dans le fichier produit |
| `assets/` | la figure réellement rendue par insee-viz-mcp |
| `build.py` | Markdown → `index.html` autonome, + les deux PDF avec `--pdf` |
| `index.html` | la version à ouvrir, servir ou envoyer — un seul fichier, rien à installer |
| `McpPrez-fr.pdf`, `McpPrez-en.pdf` | la version à joindre à un mail, une page 16:9 par slide |

Les deux fichiers de langue doivent déclarer **le même nombre de slides** : `build.py` s’arrête
sinon, et vérifie aussi que le fond (`bg`) est identique de part et d’autre.

## Écrire une slide

```markdown
<!-- slide bg=night eyebrow="05 — La découpe" kicker="Septembre 2026" foot="commit 3c7c92b" -->

## Trois briques, chacune utilisable seule, toutes assemblables.

Un paragraphe.
:::
Une deuxième colonne — `:::` sépare les colonnes.
```

Directives : `bg=paper|night`, `eyebrow`, `kicker`, `foot`, `spread` (répartit le contenu sur la
hauteur), `ratio="0.8fr 1.2fr"` (largeurs de colonnes), `layout=cover|end`.

Blocs de mise en page, entre triples backticks :

- ```` ```stats ```` — `valeur | légende`
- ```` ```rows ```` — `libellé | texte`
- ```` ```flow ```` — `étape | titre | détail`
- ```` ```prs ```` — `#numéro | titre | état`

`:::` pour deux ou trois colonnes, `:::full` pour un bandeau pleine largeur. Le Markdown
ordinaire reste du Markdown : `**gras**`, `` `code` ``, tableaux, listes.

## Construire

```bash
uv run --with markdown build.py                            # index.html (les deux langues)
uv run --with markdown --with playwright build.py --pdf     # + McpPrez-fr.pdf, McpPrez-en.pdf
```

`build.py` incorpore les polices et les images en base64 : `index.html` est autonome.

## Présenter

Ouvrir `index.html` : flèches pour naviguer, **`l`** ou le bouton **FR / EN** pour changer de langue,
`f` pour le plein écran, `p` pour imprimer. `index.html#7` ouvre la slide 7 ; la slide et la langue
sont mémorisées d’une session à l’autre. Chaque PDF est produit dans une seule langue.

## Publier sur GitHub Pages

Une seule chose à faire, une fois : *Settings → Pages → **Source : GitHub Actions***.
Ensuite, chaque push sur `main` déclenche `.github/workflows/pages.yml`, qui reconstruit `index.html`
depuis les deux `slides.*.md`, vérifie que le build est reproductible (diff avec le HTML versionné),
puis publie `index.html` et les deux PDF. L’URL est `https://mirlon382.github.io/McpPrez/`.

Tant que Pages n’est pas activé, le job `build` passe et seul le job `deploy` échoue
(`Failed to create deployment … Ensure GitHub Pages has been enabled`).

## Envoyer par mail

Joindre `McpPrez-fr.pdf` ou `McpPrez-en.pdf` (une page par slide, 16:9). Aucune police
à installer : elles sont embarquées dans le PDF.

## Contenu et sources

Les chiffres cités viennent des dépôts eux-mêmes : `docs/report.md` et `docs/proposal-split-3-servers.md`
de McpDiffusion, les README de McpRmes, McpMelodi, MCPortal et mcp_skills, `bench/REPORT.md` de
mcpgateway (branche `feat/clef-search`), `docs/conformity.md` d’insee-viz-mcp, l’historique GitHub des
issues et des pull requests, la spécification MCP `2026-07-28`. Le retrait d’insee.fr repose sur un
constat d’usage, pas sur une mesure. La chronologie (mois par mois, de mars à novembre 2026) est celle de
l’auteur : les dépôts ont été rendus publics progressivement à partir d’août, leurs dates de création
sont donc postérieures au travail.
Chaque dépôt porte l’étiquette bêta ; aucun n’est un produit officiel de l’Insee.

## Crédits

Polices : Newsreader (Production Type, pour Google) et IBM Plex Sans / Mono (IBM), sous
SIL Open Font License 1.1 — texte complet dans `theme/fonts/OFL.txt`. Ces licences couvrent les
fichiers de police, pas le contenu de la présentation.
La figure de la slide 15 est un rendu du serveur insee-viz (`Mirlon382/insee-viz-mcp`).
