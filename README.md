# McpPrez

**MCP à l’Insee — du POC au portefeuille de serveurs** · *MCP at Insee — from a proof of concept to a portfolio of servers*
15 slides, ~15 minutes. Français et anglais, avec un bouton **FR / EN** dans la présentation.

## Ce qu’il y a dans le dépôt

| Fichier | Rôle |
|---|---|
| `slides.fr.md` | **la présentation en français** — c’est ici qu’on écrit |
| `slides.en.md` | la même, en anglais, slide pour slide |
| `theme/deck.css` | couleurs, typographie, grilles, bascule de langue |
| `theme/fonts/` | Newsreader + IBM Plex Sans/Mono, embarquées dans le fichier produit |
| `assets/` | la figure réellement rendue par DataVizMCP |
| `build.py` | Markdown → `index.html` autonome, + les deux PDF avec `--pdf` |
| `index.html` | la version à ouvrir, servir ou envoyer — un seul fichier, rien à installer |
| `McpPrez-fr.pdf`, `McpPrez-en.pdf` | la version à joindre à un mail, une page 16:9 par slide |

Les deux fichiers de langue doivent déclarer **le même nombre de slides** : `build.py` s’arrête
sinon, et vérifie aussi que le fond (`bg`) est identique de part et d’autre.

## Écrire une slide

```markdown
<!-- slide bg=night eyebrow="06 — La découpe" kicker="19 novembre 2026" foot="Mirlon382/McpRmes" -->

## Découper, ce n’est pas diviser : c’est nommer les frontières.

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

Joindre `McpPrez-fr.pdf` ou `McpPrez-en.pdf` (≈ 330 Ko, une page par slide, 16:9). Aucune police
à installer : elles sont embarquées dans le PDF.

## Contenu et sources

Les chiffres cités viennent des dépôts eux-mêmes : `docs/report.md` de McpDiffusion, les comptages
de McpRmes et McpMelodi, `docs/conformity.md` d’insee-viz-mcp, la spécification MCP `2026-07-28`.
Chaque dépôt porte l’étiquette bêta ; aucun n’est un produit officiel de l’Insee.

## Crédits

Polices : Newsreader (Production Type, pour Google) et IBM Plex Sans / Mono (IBM), sous
SIL Open Font License 1.1 — texte complet dans `theme/fonts/OFL.txt`. Ces licences couvrent les
fichiers de police, pas le contenu de la présentation.
La figure de la slide 9 est un rendu du serveur DataVizMCP (`Mirlon382/insee-viz-mcp`).
