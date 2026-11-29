title: MCP à l’Insee — du POC au portefeuille de serveurs
description: Un protocole, un POC, un gabarit, et un agent qui pousse des pull requests.

<!-- slide layout=cover bg=night eyebrow="Model Context Protocol · Insee · novembre 2026" kicker="15 slides · 15 minutes" meta="mirlon — Insee · novembre 2026|Sources et dépôts en fin de présentation" -->

# Donner à un modèle<br>les moyens de lire<br>les données publiques

Du premier serveur MCP à un portefeuille de serveurs : le protocole, un POC, un gabarit, et un agent qui pousse des *pull requests*.

<!-- slide bg=paper eyebrow="01 — Le problème" spread kicker="N clients × M sources" foot="Le protocole ne remplace pas les sources : il remplace les raccords" -->

## Chaque client parle sa langue.<br>Chaque source a la sienne.

<figure>
<svg viewBox="0 0 780 430" role="img" aria-label="Quatre clients reliés à trois sources">
<text x="0" y="14" class="m">AVANT — INTÉGRATIONS DÉDIÉES, 12 RACCORDS</text>
<line class="ln" x1="180" y1="92" x2="520" y2="120"/><line class="ln" x1="180" y1="92" x2="520" y2="212"/><line class="ln" x1="180" y1="92" x2="520" y2="304"/>
<line class="ln" x1="180" y1="176" x2="520" y2="120"/><line class="ln" x1="180" y1="176" x2="520" y2="212"/><line class="ln" x1="180" y1="176" x2="520" y2="304"/>
<line class="ln" x1="180" y1="260" x2="520" y2="120"/><line class="ln" x1="180" y1="260" x2="520" y2="212"/><line class="ln" x1="180" y1="260" x2="520" y2="304"/>
<line class="ln" x1="180" y1="344" x2="520" y2="120"/><line class="ln" x1="180" y1="344" x2="520" y2="212"/><line class="ln" x1="180" y1="344" x2="520" y2="304"/>
<text x="0" y="98">Claude</text><text x="0" y="182">ChatGPT</text><text x="0" y="266">VS Code</text><text x="0" y="350">Cursor</text>
<text x="536" y="126">insee.fr</text><text x="536" y="218">Melodi</text><text x="536" y="310">RMeS</text>
<text x="0" y="404" class="m">QUATRE CLIENTS × TROIS SOURCES = DOUZE VOCABULAIRES à TENIR</text>
</svg>
</figure>
:::
<figure>
<svg viewBox="0 0 780 430" role="img" aria-label="Quatre clients reliés par MCP à deux serveurs">
<text x="0" y="14" class="m">APRÈS — UN PROTOCOLE, 6 RACCORDS</text>
<line class="ln-a" x1="180" y1="92" x2="330" y2="212"/><line class="ln-a" x1="180" y1="176" x2="330" y2="212"/>
<line class="ln-a" x1="180" y1="260" x2="330" y2="212"/><line class="ln-a" x1="180" y1="344" x2="330" y2="212"/>
<rect class="box" x="330" y="186" width="96" height="52"/>
<text x="378" y="218" text-anchor="middle" fill="var(--accent)">MCP</text>
<line class="ln-a" x1="426" y1="212" x2="540" y2="140"/><line class="ln-a" x1="426" y1="212" x2="540" y2="290"/>
<text x="0" y="98">Claude</text><text x="0" y="182">ChatGPT</text><text x="0" y="266">VS Code</text><text x="0" y="350">Cursor</text>
<text x="556" y="146">McpRmes</text><text x="556" y="296">McpMelodi</text>
<text x="0" y="404" class="m">QUATRE CLIENTS + DEUX SERVEURS = SIX RACCORDS, UN SEUL CONTRAT</text>
</svg>
</figure>

<!-- slide bg=night eyebrow="02 — Le protocole" spread kicker="JSON-RPC 2.0 · révision 2026-07-28" foot="La même sémantique sur chaque transport" -->

## Trois participants, trois primitives, deux transports.

<figure>
<svg viewBox="0 0 780 340" role="img" aria-label="Hôte, clients, serveurs">
<rect class="box" x="0" y="34" width="330" height="250"/>
<text x="0" y="20" class="m">HÔTE</text>
<text x="18" y="66" font-size="20">Claude Code</text>
<line class="ln" x1="16" y1="84" x2="314" y2="84"/>
<text x="18" y="122">client 1</text><text x="18" y="166">client 2</text><text x="18" y="210">client 3</text>
<text x="18" y="262" class="m">UNE CONNEXION PAR SERVEUR</text>
<line class="ln-a" x1="330" y1="116" x2="500" y2="80"/><line class="ln-a" x1="330" y1="160" x2="500" y2="166"/><line class="ln-a" x1="330" y1="204" x2="500" y2="252"/>
<rect class="box" x="500" y="56" width="240" height="48"/><text x="516" y="86">serveur A</text>
<rect class="box" x="500" y="142" width="240" height="48"/><text x="516" y="172">serveur B</text>
<rect class="box" x="500" y="228" width="240" height="48"/><text x="516" y="258">serveur C</text>
</svg>
<figcaption>L’hôte est l’application ; le client est le câble ; le serveur, la prise.</figcaption>
</figure>
:::
**Tools** — des fonctions que le modèle appelle. **Resources** — du contexte adressable. **Prompts** — des gabarits de tâche.

**Elicitation** — le serveur demande une précision à l’utilisateur, au milieu d’un appel.

**Utilitaires** — progression, annulation, souscriptions, pagination, cache, erreurs typées.

```rows
stdio | JSON délimité par saut de ligne, dans un sous-processus lancé par le client
Streamable HTTP | un POST par message vers un point d’entrée unique ; réponse JSON ou flux SSE
```

<!-- slide bg=night eyebrow="03 — Ce qui a changé" kicker="La révision qui rend un serveur déployable" foot="spécification 2026-07-28 · modelcontextprotocol.io" -->

## Le protocole a cessé d’être une session pour devenir une requête.

### Sans état
Plus de poignée de main `initialize` : chaque requête porte sa version et ses capacités dans `params._meta`. La découverte se fait par `server/discover`.
:::
### Conséquence
Plusieurs répliques derrière un répartiteur, sans affinité de session. Un serveur MCP devient un service web ordinaire — donc opérable.
:::
### Extensions
**Tasks** (bêta) pour les traitements longs, **Skills over MCP** (bêta) pour livrer des modes d’emploi, **MCP Apps** (stable) pour l’interface.
:::full

```rows
Avant | `initialize` ouvrait une session ; l’identifiant de session voyageait ensuite dans un en-tête
Après | chaque requête est autoportante : version et capacités dans `params._meta`
Effet | un serveur sans état, donc plusieurs répliques derrière un répartiteur — sans affinité
```

La compatibilité avec les versions à initialisation est assurée par détection d’époque, pas par rupture. Et trois choses que je n’ai pas eu à écrire, qui décident pourtant de la mise en production : l’authentification, les tâches longues, l’affichage.

<!-- slide bg=paper eyebrow="04 — Le premier POC" spread kicker="McpDiffusion · InseeFrLab · 3 août 2026" foot="Étiquette assumée : bêta, données figées à juillet 2026" -->

## Trois sources Insee, un seul point d’entrée.

Un serveur FastMCP déployé sur la SSP Cloud, qui expose les publications, le catalogue Melodi et l’ontologie RMeS comme des outils natifs. **Douze outils**, un endpoint HTTP.

```rows
insee.fr | 5 outils — accueil, publications, Informations rapides, chiffres clés ; lecture du HTML public
Melodi | 3 outils — catalogue, modalités, observations ; REST + Elasticsearch
RMeS | 3 outils — graphes nommés, description d’une ressource, SPARQL libre
+ extras | `send_feedback` — la seule écriture du système, et elle ne touche pas aux données
```

`https://mcpdiffusion.lab.sspcloud.fr/mcp` — image Docker à chaque fusion, trois manifestes Kubernetes, Elasticsearch restauré depuis un instantané.
:::
```json
# tools/call — le modèle interroge l’ontologie
{"jsonrpc":"2.0","id":7,
 "method":"tools/call",
 "params":{
   "name":"search_rmes_graphs",
   "arguments":{"graph_category":"nomenclatures"}}}

# 42 graphes : naf2025, cpfr21, coicop2018…
```

Chaque requête porte sa version dans `params._meta`. Le serveur ne garde rien entre deux appels.

<!-- slide bg=paper eyebrow="05 — Ce que le POC a appris" kicker="55 commits · 107 fichiers · +6 880 / −3 897" foot="docs/report.md — rapport de refonte, branche feat/refacto-clean-archi-2" spread -->

## Le code marchait.<br>Le serveur, non.

```stats
131 → 0 | marqueurs « Fixme » après revue
7 → 31 | variables de configuration, typées
23 → 58 | modules nommés par responsabilité
```

1. **Une dépendance d’infrastructure cachée.** Sans Elasticsearch, un seul outil sur onze répond. Le reste échoue — et le disait mal.
2. **Des erreurs qui n’arrivaient jamais au client.** `ApiError` n’hérite pas de `TransportError` : l’exception traversait la frontière sans message.
3. **Un seul processus, douze outils.** Douze descriptions dans la fenêtre de contexte, pour des questions qui n’en demandent qu’une ou deux.
4. **Un déploiement, trois métiers.** Redémarrer le serveur pour changer le scraping d’insee.fr, c’est coupler deux choses qui n’ont rien à voir.

> Un serveur MCP n’est pas un script qui expose des fonctions : c’est un service, avec ses pannes et ses silences.

<!-- slide bg=night eyebrow="06 — La découpe" spread kicker="19 novembre 2026 · un serveur, une source" foot="Mirlon382/McpRmes · Mirlon382/McpMelodi · Etalab 2.0" -->

## Découper, ce n’est pas diviser : c’est nommer les frontières.

### McpRmes — le sens
Trois outils sur le point SPARQL que n’importe qui interroge à la main. **711 graphes, 4 476 969 triplets**, dont 645 rapports de qualité et 42 nomenclatures.

Aucune dépendance locale : RMeS dit ce que les statistiques *veulent dire*. Les écritures sont refusées avant tout envoi, et un `LIMIT` est ajouté aux requêtes qui n’en ont pas.

```rows
search_rmes_graphs | quels graphes existent, par famille
describe_rmes_resource | toutes les propriétés d’une URI, dans les deux sens
run_rmes_sparql | le reste, en SPARQL libre — borné
```
:::
### McpMelodi — la mesure
Trois outils, dont un qui ne demande rien : l’API publique, sans clé. **163 jeux de données, 31 champs de métadonnées**.

Les deux outils de recherche attendent un index Elasticsearch qui n’est pas encore publié. Sans `ES_HOST`, le serveur démarre quand même et répond par un message qui dit précisément ce qui manque.

```rows
get_melodi_observations | les lignes d’un jeu de données, filtrées — sans index
search_melodi_datasets | quel jeu couvre ce sujet, et quelles colonnes
search_melodi_modalities | le code exact d’une modalité
```

Ce qui a été gagné : deux cycles de vie, deux périmètres de panne, deux contextes d’outils. Ce qui a été perdu : une question qui traverse les deux sources demande maintenant deux appels — ce qu’un agrégateur doit réparer.

<!-- slide bg=paper eyebrow="07 — Le gabarit" spread spread kicker="McpSquelette · 16 novembre 2026 · « Just the tools. »" foot="Python 3.12 · FastMCP 4 · uv · une seule commande pour démarrer" -->

## Ce qui restait à écrire à chaque fois, écrit une fois.

Quatre serveurs plus tard, la même liste revenait. Le gabarit la prend en charge : vous écrivez vos modèles et vos fonctions d’outil, le reste est déjà là — et il ne demande pas de connaître le protocole.

```rows
Configuration | une classe typée, lue de l’environnement ou d’un `.env`
Journalisation | une ligne par événement, niveau réglable, middleware requête et outil
Limitation | fenêtre glissante par adresse cliente, 100 req/min par défaut
Contrat d’erreur | un type d’exception dont le message atteint réellement l’appelant, avec des codes
Hôtes et origines | contrôle de `Host` et `Origin` contre une liste blanche
```
:::
```rows
Durée de vie | un client HTTP et un magasin d’état, ouverts au démarrage, fermés à l’arrêt
Conteneur | multi-étapes, non-root, healthcheck, uv épinglé, construction reproductible
Kubernetes | Service, Deployment, Ingress, avec les variables qui comptent
Transports | Streamable HTTP pour un serveur déployé, stdio pour un client qui lance le processus
Portes qualité | ruff, pytest qui parle le vrai protocole, les deux à chaque push
```

Et un mode d’emploi pour l’agent : `skills/mcpsquelette/SKILL.md`, plus `scripts/new_tool.py` qui écrit un outil dans ses quatre fichiers, avec son test. Trois des dépôts suivants en descendent ; aucun n’a réécrit son `server.py`.

<!-- slide bg=night eyebrow="08 — La passerelle" kicker="MCPortal · InseeFrLab · Rust 1.88 · 12 novembre 2026" foot="Rust, rustls, rmcp — aucune dépendance système" -->

## Trop de serveurs est un problème de contexte, pas de transport.

Une passerelle Rust lit un registre YAML et expose tous les serveurs déclarés comme **un seul serveur**. Trois outils au lieu de quarante :

```rows
search_tools | recherche plein texte (BM25) sur l’inventaire ; rend le nom et le schéma d’entrée
call_tool | appelle un outil amont par son nom complet `{serveur}_{outil}`, après validation JSON Schema
send_feedback | trace un retour utilisateur dans les journaux, étiquette FEEDBACK
```
:::
<figure>
<svg viewBox="0 0 780 300" role="img" aria-label="Client, passerelle, trois serveurs amont">
<rect class="box" x="0" y="112" width="190" height="56"/><text x="14" y="146">Claude Code</text>
<line class="ln-a" x1="190" y1="140" x2="300" y2="140"/><text x="198" y="124" class="m">HTTP</text>
<rect class="box" x="300" y="76" width="180" height="128"/>
<text x="316" y="104">MCPortal</text><text x="316" y="132" class="m">REGISTRE YAML</text><text x="316" y="158" class="m">SANS ÉTAT</text><text x="316" y="184" class="m">3 OUTILS</text>
<line class="ln" x1="480" y1="104" x2="580" y2="70"/><line class="ln" x1="480" y1="140" x2="580" y2="146"/><line class="ln" x1="480" y1="176" x2="580" y2="222"/>
<text x="596" y="74">insee</text><text x="596" y="150">melodi</text><text x="596" y="226">geodata</text>
<text x="300" y="246" class="m">SANTÉ DES AMONTS</text>
<text x="300" y="266" class="m">CONCURRENCE BORNÉE · MÉTRIQUES</text>
</svg>
<figcaption>Démo : mcportal.lab.sspcloud.fr/mcp, données Insee et IGN. Protocole 2026-07-28, et clients antérieurs.</figcaption>
</figure>

Le catalogue est aussi servi en ressources — `catalog://servers`, `/domains`, `/guide` — lisibles sans consommer de contexte.
:::full
Relais transparent (progression, annulation, échanges multi-tours) · un amont en panne ne casse ni le catalogue ni les autres · journaux JSON, métriques Prometheus, `/health`, `/ready` : déployable tel quel.

<!-- slide bg=paper eyebrow="09 — DataVizMCP" kicker="insee-viz-mcp · 24 novembre 2026 · MCP Apps" foot="Chaque rendu est audité contre la figure qu’il copie — docs/conformity.md" ratio="0.78fr 1.22fr" -->

## Un modèle ne doit pas improviser une figure.

Demandez « un graphique » à un modèle généraliste : vous obtenez un donut en dégradé et un axe tronqué. Ce serveur répond avec les formes que l’Insee publie réellement — **232 figures, 116 publications**, comptées dans les spécifications Highcharts servies en XML sur insee.fr.

```rows
Courbe | 53 figures · 23 %
Barres horizontales | 48 · 21 % — dont 14 empilées
Colonnes | 41 · 18 % — dont 12 empilées
Carte | 40 · 17 % — choroplèthe, et 9 en symboles
Combo | 18 · 8 % — colonnes + courbe, second axe
```
:::
<figure>
<img src="assets/figure-barres.png" alt="Figure Insee rendue par le serveur : temps d’accès aux services de la vie courante">
<figcaption>Rendu par le serveur — de 2,3 à 8,1 minutes selon le type de commune, avec le bloc Lecture / Champ / Source.</figcaption>
</figure>
:::full
Le modèle remplit un schéma typé ; le serveur valide les métadonnées et rend un SVG déterministe. **47 % des figures publiées portent quatre séries ou plus**, 19 % sont empilées, et **aucune des 232 n’est un camembert**.

<!-- slide bg=paper eyebrow="10 — Le portefeuille" spread kicker="Quatre mois, six dépôts, une seule grammaire" foot="Mirlon382/* · McpDiffusion et MCPortal sous InseeFrLab" -->

## Ce qui se répète est devenu le socle.

| Couche | Dépôt | Rôle |
|---|---|---|
| Clients | Claude Code, ChatGPT, VS Code, Cursor | le protocole, des deux côtés |
| Passerelle | **MCPortal** · Rust · 12/11 | trois outils au lieu de quarante, catalogue en ressources |
| Serveurs | **McpRmes** · 19/11 | le sens — ontologie, 711 graphes |
| | **McpMelodi** · 19/11 | la mesure — catalogue, observations |
| | **DataVizMCP** · 24/11 | la forme — sept figures, MCP Apps |
| | **mcp_skills** · 28/11 | le mode d’emploi — des Skills servis en MCP |
| Socle | **McpSquelette** · 16/11 | ce dont les trois serveurs descendent |
| Sources | rdf.insee.fr · api.insee.fr · insee.fr | ce que personne ne réécrit |

Le POC d’août est resté le laboratoire : c’est là que les erreurs ont été trouvées. Les serveurs de novembre sont ce qu’on obtient quand on cesse de les corriger une par une.

<!-- slide bg=night eyebrow="11 — Travailler avec un agent" kicker="9 issues · 10 pull requests · 0 fusion sans revue" foot="insee-viz-mcp — 9 issues fermées, 10 PR fusionnées, 96 tests" spread -->

## J’écris le problème.<br>L’agent écrit la branche.

DataVizMCP a été construit comme ça : neuf issues rédigées à la main, dix *pull requests* ouvertes par un compte dédié, une par issue, chacune fusionnée après revue.

```flow
1 · humain | Issue | Le comportement attendu, les cas limites, la définition de « fini ».
2 · agent | Branche | Il lit le dépôt, le gabarit et la documentation du framework.
3 · agent | PR + tests | ruff, pytest sur le vrai protocole, un commit par intention.
4 · humain | Revue | Le diff, pas le récit. Ce qui n’est pas testé ne passe pas.
5 · humain | Fusion | La signature reste humaine : c’est elle qui engage l’institution.
```
:::full
```prs
#10 | feat(style) : palette web Insee + primitives de mise en page mesurées | fusionnée
#11 | feat(series) : 9 courbes, 8 barres groupées, second axe, axe log | fusionnée
#16 | feat(maps) : quatre rampes, libellés Insee, crédit, carte en symboles | fusionnée
#19 | chore : image publiée sur étiquette, SECURITY, actions ouvertes | fusionnée
```
:::
Le compte `mirlon-agent` est séparé, son jeton limité aux dépôts concernés : pas d’OAuth large sur le compte principal.
:::
Jamais de `push` sur `main` : une branche, une PR, une revue. La protection de branche rend la règle exécutoire, pas seulement promise.

<!-- slide bg=paper eyebrow="12 — Le poste de travail de l’agent" kicker="Ce qu’on donne à lire décide de ce qu’il écrit" foot="docs.gofastmcp.com · skills/mcpsquelette · .claude/rules · pytest" -->

## La documentation, servie par le protocole qu’elle décrit.

### 01 · La doc du framework en MCP
FastMCP publie sa documentation derrière un serveur MCP : l’agent lit la référence du framework *dans* le protocole qu’il utilise. Plus de version périmée dans un prompt.

### 02 · Un mode d’emploi dans le dépôt
Chaque dépôt porte son `SKILL.md` : quand appeler quel outil, quels pièges. Le gabarit en livre un ; `mcp_skills` le publie comme serveur.
:::
### 03 · Des règles opposables
`.claude/rules/` : erreurs, journalisation, Python, git. Courtes, vérifiables, versionnées avec le code qu’elles gouvernent.

### 04 · Une CI qui parle le protocole
Les tests montent un client FastMCP réel et appellent les outils. Un schéma cassé échoue en intégration continue, pas en démonstration.

```python
# ce que l’agent doit écrire — et rien d’autre
@mcp.tool
async def search_rmes_graphs(
    graph_category: str | None = None,
    store: RmesStore = Depends(get_store),
) -> GraphList: ...
```
:::full
Les dépendances injectées ne figurent pas dans le schéma vu par le modèle : l’outil expose ce qu’il faut, pas ce qu’il utilise.

<!-- slide bg=paper eyebrow="13 — Ce que ça change pour une institution" spread kicker="Trois choses qui survivront au prochain framework" foot="McpSquelette · MCPortal · DataVizMCP — tous en bêta, tous réversibles" -->

## Le code se réécrit.<br>Le contrat, non.

### Ce qui se réutilise
Pas les outils : le contrat d’erreur, les limites de débit, les instructions de poignée de main, les tests qui parlent le protocole. C’est ce qui a été extrait dans le gabarit.
:::
### Ce qui se publie
Un serveur MCP est un produit éditorial. Dire ce qu’il ne sait pas — bêta, instantanés de juillet 2026, index absent — est une fonctionnalité, pas un aveu.
:::
### Ce qui reste humain
Le périmètre, la revue, la mise en production. L’agent propose un diff ; il n’engage pas l’institution qui le signe.
:::full

```rows
Coût évité | réécrire l’infrastructure à chaque source : configuration, journaux, limites, conteneur, manifestes
Coût accepté | une revue par PR, et un compte agent à administrer comme un collègue
```

La question n’est plus « peut-on exposer nos données à un modèle ? » mais « quel contrat passe la revue, et qui le signe ? ».

<!-- slide layout=end bg=night eyebrow="14 — Pour finir" kicker="Ce que le protocole ne standardise pas" foot="novembre 2026" -->

# Le protocole standardise le transport. Ni le jugement, ni la mise en production.

Mirlon382/McpRmes · McpMelodi · McpSquelette<br>mcp_skills · insee-viz-mcp · McpPrez<br>InseeFrLab/McpDiffusion · MCPortal
:::
Questions — et si vous voulez une démonstration, le serveur RMeS répond sans base de données.

Étiquette bêta sur chaque dépôt ; aucun n’est un produit officiel de l’Insee.
