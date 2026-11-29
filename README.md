# McpPrez

Présentation **MCP à l’Insee — du POC au portefeuille de serveurs** (15 slides, ~15 min).

Le contenu vit dans un seul fichier Markdown. Le reste est du thème.

## Ce qu’il y a dans le dépôt

| Fichier | Rôle |
|---|---|
| `slides.md` | **la présentation** — c’est ici qu’on écrit, pas dans le HTML |
| `theme/deck.css` | couleurs, typographie, grilles, pagination |
| `theme/fonts/` | Newsreader + IBM Plex Sans/Mono, embarquées dans le fichier produit |
| `assets/` | figures réelles utilisées dans les slides |
| `build.py` | Markdown → `index.html` autonome (et `--pdf`) |
| `index.html` | la version à ouvrir, servir ou envoyer — un seul fichier, rien à installer |
| `McpPrez.pdf` | la version à joindre à un mail, une page par slide (16:9) |

## Écrire une slide

```markdown
<!-- slide bg=night eyebrow="06 — La découpe" kicker="19 novembre 2026" foot="Mirlon382/McpRmes" -->

## Découper, ce n’est pas diviser : c’est nommer les frontières.

Un paragraphe.
:::
Une deuxième colonne — `:::` sépare les colonnes.
```

Directives utiles : `bg=paper|night`, `eyebrow`, `kicker`, `foot`, `spread` (répartit le
contenu sur la hauteur), `ratio="0.8fr 1.2fr"` (largeurs de colonnes), `layout=cover|end`.

Blocs de mise en page, entre triples backticks :

- ```` ```stats ```` — `valeur | légende`
- ```` ```rows ```` — `libellé | texte`
- ```` ```flow ```` — `étape | titre | détail`
- ```` ```prs ```` — `#numéro | titre | état`

`:::` suffit pour deux ou trois colonnes ; `:::full` reprend toute la largeur (bandeaux).
Le Markdown ordinaire reste du Markdown : `**gras**`, `` `code` ``, tableaux, listes.

## Construire

```bash
uv run --with markdown build.py            # index.html
uv run --with markdown --with playwright build.py --pdf   # + McpPrez.pdf
```

`build.py` incorpore les polices et les images en base64 : `index.html` est autonome,
il s’ouvre hors ligne et se comporte comme un fichier unique.

## Présenter

Ouvrir `index.html` : flèches pour naviguer, `f` pour le plein écran, `p` pour imprimer.
`index.html#7` ouvre directement la slide 7. La position est mémorisée d’une session à l’autre.

## Publier sur GitHub Pages

Le dépôt contient déjà `index.html` : *Settings → Pages → Deploy from a branch → `main` / root*
suffit. Le workflow `.github/workflows/pages.yml` fait la même chose en reconstruisant depuis
`slides.md` à chaque push (nécessite *Settings → Pages → Source : GitHub Actions*).

## Envoyer par mail

Joindre `McpPrez.pdf` (≈ 350 Ko, une page par slide au format 16:9). Aucune police à installer :
elles sont embarquées dans le PDF.

## Contenu et sources

Les chiffres cités viennent des dépôts eux-mêmes : `docs/report.md` de McpDiffusion,
les comptages de McpRmes et McpMelodi, `docs/conformity.md` d’insee-viz-mcp, la spécification
MCP `2026-07-28`. Chaque dépôt porte l’étiquette bêta ; aucun n’est un produit officiel de l’Insee.
