title: Connecter les LLM à l’Insee — une étude de cas sur MCP
description: De McpDiffusion à un portefeuille de serveurs MCP ouverts sur les données de l’Insee.

<!-- slide layout=cover bg=night eyebrow="Model Context Protocol" meta="mirlon — Insee · novembre 2026" -->

# Connecter les LLM<br>à l’Insee

Une étude de cas sur MCP.

<!-- slide bg=night eyebrow="01 — MCP, en une slide" spread kicker="Model Context Protocol" foot="Un standard ouvert : le même serveur sert Claude, ChatGPT ou un éditeur de code" -->

## MCP expose des outils qui font l’interface avec les données de l’Insee.

<figure>
<svg viewBox="0 0 780 300" role="img" aria-label="Un modèle, un serveur MCP, les données de l’Insee">
<rect class="box" x="0" y="96" width="200" height="108"/>
<text x="16" y="130">Un LLM</text><text x="16" y="160" class="m">CLAUDE, CHATGPT,</text><text x="16" y="182" class="m">UN ÉDITEUR…</text>
<line class="ln-a" x1="200" y1="150" x2="290" y2="150"/><text x="206" y="134" class="m">APPEL</text>
<rect class="box" x="290" y="60" width="200" height="180"/>
<text x="306" y="94">Serveur MCP</text><line class="ln" x1="306" y1="108" x2="474" y2="108"/>
<text x="306" y="140" class="m">OUTIL</text><text x="306" y="170" class="m">OUTIL</text><text x="306" y="200" class="m">OUTIL</text>
<line class="ln-a" x1="490" y1="120" x2="580" y2="96"/><line class="ln-a" x1="490" y1="180" x2="580" y2="204"/>
<rect class="box" x="580" y="70" width="200" height="52"/><text x="596" y="102">Melodi</text>
<rect class="box" x="580" y="178" width="200" height="52"/><text x="596" y="210">RMeS</text>
<text x="580" y="262" class="m">DONNÉES INSEE</text>
</svg>
<figcaption>Le modèle ne lit pas la base : il appelle un outil, qui interroge la source et rend la réponse.</figcaption>
</figure>
:::
```rows
Le modèle | reçoit une question en langage naturel et choisit l’outil qui peut y répondre
L’outil | une fonction, décrite par un nom, des paramètres et une phrase : c’est tout ce que le modèle en voit
La donnée | reste à l’Insee : l’outil interroge la source à la demande et rend un résultat à jour
Le standard | un serveur écrit une fois fonctionne avec tous les clients qui parlent MCP
```

Tout ce qui suit est une histoire d’outils : lesquels exposer, comment les découper, comment les livrer.

<!-- slide bg=paper eyebrow="02 — L’histoire en six étapes" spread kicker="Mars → novembre 2026" foot="Rendu public progressivement, à partir d’août 2026" -->

## Un serveur, puis trois, puis deux — et de quoi en fabriquer d’autres.

```flow
1 · mars → août | McpDiffusion | Un serveur, trois sources Insee, douze outils : le POC.
2 · septembre | insee.fr retiré | La découpe en trois briques, puis le retrait d’insee.fr : la recherche web fait aussi bien.
3 · octobre | Deux serveurs | McpMelodi et McpRmes prennent leur autonomie.
4 · oct. → nov. | La passerelle | mcpgateway en Python, puis MCPortal en Rust.
5 · novembre | McpSquelette | Le socle technique commun : un serveur MCP nu, empaqueté, livrable.
6 · novembre | Prototypes | insee-viz, une MCP App ; mcp_skills, des skills servis en MCP.
```

> Le fil rouge : l’ouverture. Depuis août, les dépôts deviennent publics un à un — c’est ce qui permet à une IA d’auditer, d’ouvrir des issues et de coder, et à chacun de juger sur pièces.

<!-- slide bg=paper eyebrow="03 — Le premier POC" spread kicker="McpDiffusion · mars → août 2026 · InseeFrLab" foot="Étiquette assumée : bêta, données figées à juillet 2026" -->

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

Le modèle ne reçoit ni URL ni documentation d’API : un nom d’outil, un schéma d’entrée, une description.

<!-- slide bg=paper eyebrow="04 — Ce que le POC a appris" kicker="McpDiffusion · mars → août 2026" foot="docs/report.md — rapport de refonte de McpDiffusion" spread -->

## Le code marchait.<br>Le serveur, non.

### Des dépendances
Trois sources dans un seul processus : la même image, le même déploiement, le même redémarrage.

Elasticsearch ne sert qu’aux recherches insee.fr et Melodi. RMeS n’en a aucun besoin — et en dépendait quand même.
:::
### Des redondances
Douze descriptions d’outils chargées dans chaque conversation, pour des questions qui n’en demandent qu’une ou deux.

Cinq outils insee.fr qui refont ce que la recherche web du client fait déjà.
:::full

> La suite de l’histoire tient en deux gestes : couper les dépendances, supprimer les redondances.

<!-- slide bg=night eyebrow="05 — La découpe" spread kicker="Septembre 2026 · 112 fichiers, aucun outil renommé" foot="docs/proposal-split-3-servers.md · commit 3c7c92b" -->

## Trois briques, chacune utilisable seule, toutes assemblables.

```rows
Même connecteur | HTTP MCP, même poignée de main, mêmes codes d’erreur, même format de journal, même route de santé
Aucun état partagé | son processus, son port, son environnement, sa limite de débit, son périmètre de panne
Dépendances honnêtes | une brique ne déclare que ce qu’elle utilise : RMeS n’embarque plus Elasticsearch
Tout sous-ensemble | une, deux ou trois briques — et l’ancien tout-en-un, devenu un assemblage
Aucune sœur connue | une brique n’importe pas l’autre ; le routage entre briques part à la passerelle
Ses propres consignes | le texte de poignée de main est écrit par brique
```
:::
```text
packages/
  core/      create_server(), réglages,
             erreurs, journaux, /health
  insee/     5 outils — insee.fr
  melodi/    3 outils
  rmes/      3 outils — sans Elasticsearch

src/mcpdiffusion/   l’agrégat : monte les trois,
                    11 outils, noms inchangés
bricks.yaml         une source pour compose,
                    les .env et le registre
```

L’outil de retour utilisateur quitte l’agrégat : 12 → 11 outils. Un `SKILL.md` par brique.

<!-- slide bg=paper eyebrow="06 — Retirer insee.fr" spread kicker="Septembre 2026 · un constat d’usage, pas un benchmark" foot="InseeFrLab/McpDiffusion · PR #11 « Clean mcp from insee tools »" -->

## Le meilleur outil est parfois celui qu’on supprime.

### Ce que la brique coûtait
Cinq outils, un index Elasticsearch des publications à tenir à jour, et un scraper du HTML public — `trafilatura`, `bs4` — qui casse dès que la page change.
:::
### Ce que le client sait déjà faire
Chercher une publication sur insee.fr et la lire : la recherche web intégrée aux clients le fait aussi bien, souvent mieux, sans rien à maintenir de notre côté.
:::
### Ce qui reste
Ce que la recherche web ne sait pas faire : des observations filtrées par code de modalité (Melodi), des métadonnées interrogées en SPARQL (RMeS).
:::full

> Un outil MCP mérite sa place là où il fait mieux que ce que le client possède déjà. Ailleurs, c’est du contexte consommé et du code à entretenir.

Cinq outils sur douze en moins : le portefeuille se concentre sur deux serveurs.

<!-- slide bg=night eyebrow="07 — Deux serveurs" spread kicker="Octobre 2026 · un dépôt par source" foot="Mirlon382/McpRmes · Mirlon382/McpMelodi · licence Etalab 2.0" -->

## Un serveur par source, un contrat par serveur.

### McpRmes — le sens
**Sept outils** en lecture seule, 94 tests. Quatre posent les questions qu’un modèle écrirait mal en SPARQL ; trois donnent l’accès brut.

```rows
Questions | `search_concepts`, `describe_scheme`, `walk_hierarchy`, `get_quality_report`
Accès brut | `search_rmes_graphs`, `describe_rmes_resource`, `run_rmes_sparql`
Garde-fous | écritures et `SERVICE` refusés avant tout envoi ; `LIMIT` ajouté et signalé ; pagination
Contexte | la table des vocabulaires est une ressource, `rmes://vocabularies` : payée seulement si on écrit du SPARQL
```
:::
### McpMelodi — la mesure
**Trois outils** en lecture seule, 32 tests. Un seul n’a besoin de rien : l’API publique, sans clé.

```rows
Sans index | `get_melodi_observations` — les lignes d’un jeu de données, filtrées
Avec index | `search_melodi_datasets`, `search_melodi_modalities` — un index Elasticsearch pas encore publié
Dégradation | sans `ES_HOST`, le serveur démarre et répond par un message qui dit précisément ce qui manque
```
:::full
Gagné : deux cycles de vie, deux périmètres de panne, deux contextes d’outils. Perdu : une question qui traverse les deux sources demande deux serveurs — ce qu’une passerelle doit réparer.

<!-- slide bg=paper eyebrow="08 — L’idée de passerelle" spread kicker="mcpgateway · Python · octobre 2026" foot="Mirlon382/mcpgateway — le prototype qui a validé l’idée" -->

## Trop de serveurs est un problème de contexte, pas de transport.

### Le problème
Chaque serveur MCP ajoute ses descriptions d’outils au contexte du modèle, et une adresse à configurer dans chaque client.

Découper McpDiffusion l’aggrave : plus de serveurs, et plus personne pour dire lequel répond à quelle question.
:::
### L’idée
Un seul point d’entrée devant tous les serveurs.

```rows
Sans passerelle | une adresse par serveur ; tous les outils de tous les serveurs dans le contexte
Avec | une seule adresse ; le modèle cherche l’outil dont il a besoin, puis l’appelle
Ajouter un serveur | une ligne dans un registre — aucun client à reconfigurer
Orienter | un guide dit quelle source répond à quel type de question
```
:::full
Un prototype en Python, mcpgateway, a suffi à valider l’idée. Restait à décider pour qui, et avec quoi l’écrire.

<!-- slide bg=night eyebrow="09 — Deux passerelles" spread kicker="Un usage externe, un usage interne" foot="MCPortal V1 : pas d’authentification (ADR-0005) · issue #8 : serveurs authentifiés" -->

## Une passerelle qu’on annonce, une passerelle qu’on garde.

### Publique — annoncée
Le point d’entrée qu’on communique à l’extérieur : les serveurs MCP de l’Insee, et ceux d’autres administrations.

```rows
Pour qui | tout utilisateur d’un client MCP : Claude, ChatGPT, un éditeur
Amonts | les serveurs Insee — et l’IGN, déjà fédéré dans la démo
Données | publiques, en lecture seule
État | en démonstration : mcportal.lab.sspcloud.fr/mcp
```
:::
### Interne — à construire
Le point d’entrée des agents de l’Insee : exposer des ressources et des outils aux data scientists et aux informaticiens.

```rows
Pour qui | data scientists et informaticiens de l’Insee
Amonts | des serveurs internes, que chaque équipe déclare au registre
Données | ce qui ne sort pas : il faut une authentification
État | visé ; la V1 n’authentifie ni les appelants ni les amonts
```
:::full
Ajouter un serveur à l’une ou à l’autre, c’est une ligne de YAML : la question « où publier mon MCP ? » a enfin une réponse.

<!-- slide bg=paper eyebrow="10 — MCPortal" kicker="InseeFrLab/MCPortal · Rust 1.88 · novembre 2026" foot="rmcp, rustls, bm25 — aucune dépendance système · 9 ADR · 46 tests" -->

## Réécrite en Rust, pour la performance et la sûreté.

La passerelle lit le registre et expose tous les serveurs déclarés comme **un seul serveur** — trois outils au lieu de quarante :

```rows
search_tools | recherche plein texte (BM25) sur l’inventaire ; rend le nom et le schéma d’entrée
call_tool | appelle un outil amont par son nom complet `{serveur}_{outil}`, après validation JSON Schema
send_feedback | trace un retour utilisateur dans les journaux, étiquette FEEDBACK
```

Le catalogue est servi en ressources — `catalog://servers`, `/domains`, `/guide` — lisibles sans consommer de contexte.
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
:::full
```stats
≈ 0,9 ms | surcoût mesuré par appel relayé
3 400 | lignes de Rust
0 | session : plusieurs répliques, sans affinité
```

Relais transparent (progression, annulation, échanges multi-tours) · un amont en panne ne casse ni le catalogue ni les autres · journaux JSON, métriques Prometheus, `/health`, `/ready`.

<!-- slide bg=night eyebrow="11 — Explorer" kicker="72 intentions annotées · catalogues de 22 à 1 200 outils" foot="mcpgateway · bench/REPORT.md · branche feat/clef-search — un seul annotateur, distracteurs générés" ratio="0.9fr 1.1fr" -->

## Essayer des modèles de décision et des classifieurs pour choisir le bon outil.
:::full
```stats
74,2 % → 95,5 % | top-1 à 22 outils, BM25 → modèle
< 1 ms → 1,0 s | latence par recherche
5 à 7 / 72 | requêtes sans aucun résultat en BM25
```
:::
BM25 ne décroche pas avec la taille du catalogue : il échoue sur le **type de requête**. Sigles et paraphrases ne partagent aucun mot avec les descriptions.

Le modèle — clef-flash 9B, en local sur un GPU 16 Go — coûte environ 45 ms par outil du catalogue, à chaque recherche.
:::
| Type de requête, 250 outils | BM25 | Modèle de décision |
|---|---|---|
| Vocabulaire exact | 100 % | 100 % |
| Paraphrase | 65 % | 95 % |
| Sigle, hors vocabulaire | 30 % | 70 % |
| Ambiguïté entre outils voisins | 62 % | 100 % |
| Requête en anglais | 75 % | 100 % |
:::full
**Verdict du rapport :** garder le modèle, mais derrière un filtre par facette — le client nomme le domaine, la passerelle présélectionne 20 à 60 outils, le modèle les classe. MCPortal sert aujourd’hui du BM25 (ADR-0006).

<!-- slide bg=paper eyebrow="12 — Le socle commun" spread kicker="McpSquelette · novembre 2026 · « Just the tools. »" foot="Python 3.12 · FastMCP 4 · uv · une seule commande pour démarrer" -->

## Ce qui restait à écrire à chaque fois, écrit une fois.

Les projets MCP se multiplient, dedans comme dehors, et la même liste revient à chaque serveur. Le gabarit la prend en charge : vous écrivez vos modèles et vos fonctions d’outil — sans avoir à connaître le protocole.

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
Consignes | le texte de poignée de main, et vos docstrings comme descriptions d’outils
Transports | Streamable HTTP pour un serveur déployé, stdio pour un client qui lance le processus
Portes qualité | ruff, pytest qui parle le vrai protocole, les deux à chaque push
Guide d’agent | `skills/mcpsquelette/SKILL.md` : comment ajouter un outil correctement
```

McpRmes et McpMelodi en sont issus ; insee-viz et mcp_skills aussi. Aucun n’a réécrit son `server.py`.

<!-- slide bg=night eyebrow="13 — Empaqueter et livrer" kicker="Du clone au cluster" foot="scripts/rename.py · scripts/new_tool.py · Dockerfile · k8s/manifest.yaml · .github/workflows/ci.yml" spread -->

## Un serveur standard se livre comme un serveur standard.

```flow
1 · cloner | `git clone`, `uv sync` | Python 3.12 et uv : rien d’autre à installer.
2 · nommer | `rename.py` | Paquet, distribution, commande du conteneur, imports des tests.
3 · écrire | `new_tool.py` | Modèles, fonction, test protocolaire, enregistrement : quatre fichiers.
4 · vérifier | ruff, pytest | Les tests appellent l’outil par un vrai client `fastmcp.Client`.
5 · empaqueter | `docker build` | Multi-étapes, non-root, `uv sync --locked`. La CI attend le healthcheck.
6 · livrer | `kubectl apply` | Service, Deployment, Ingress, avec les variables qui comptent.
```

```text
client → Host/Origin → ErrorHandling → RateLimit → Timing → Logging → votre outil
```

La même chaîne de middlewares dans chaque serveur, donc les mêmes journaux, les mêmes codes d’erreur et le même manifeste : ce qui est standard à écrire devient standard à exploiter.

<!-- slide bg=paper eyebrow="14 — Prototype : insee-viz" kicker="insee-viz-mcp · novembre 2026 · MCP Apps" foot="Mirlon382/insee-viz-mcp · sept outils · 96 tests · un POC, pas un produit" ratio="0.78fr 1.22fr" -->

## Un cas d’usage, un prototype — le temps d’un trajet.

Un besoin exprimé : des figures au format Insee, directement dans la conversation. Le prototype y répond à la volée, écrit depuis les transports.

```rows
Le socle | McpSquelette : rien à réécrire, seulement les outils
La fabrication | 9 issues, 10 PR, 96 tests — en une soirée, par l’agent
Le statut | un POC : du code classique sur le squelette, fusionné sans revue
Le garde-fou | 232 figures publiées recensées : aucune n’est un camembert, le serveur le refuse
```
:::
<figure>
<img src="assets/figure-barres.png" alt="Figure Insee rendue par le serveur : temps d’accès aux services de la vie courante">
<figcaption>Rendu par le serveur — une figure au format Insee, avec le bloc Lecture / Champ / Source.</figcaption>
</figure>
:::full
Un dépôt public se travaille de n’importe où, avec n’importe quel agent : c’est ce qui rend possible un prototype entre deux gares.

<!-- slide bg=night eyebrow="15 — Prototype : mcp_skills" spread kicker="mcp_skills · novembre 2026 · Skills over MCP" foot="Mirlon382/mcp_skills · quatre outils en lecture seule · licence MIT" -->

## Une seule copie des skills, servie à tous les agents.

Un *skill* est un dossier : un `SKILL.md` et les fichiers qu’il cite. Au lieu d’une copie par poste, les skills vivent dans un dépôt, partent dans une image, et chaque agent lit la même version.

```rows
`tools/call` | quatre outils pour tout client : `skills_list`, `skill_search`, `skill_load`, `skill_read_file`
`resources/read` | chaque fichier en `skill://…`, avec un manifeste de tailles et d’empreintes SHA-256
`skills/list` | l’extension Skills : le catalogue, sans rien télécharger
```
:::
### Divulgation progressive
Les métadonnées, puis les consignes, puis un fichier à la fois. Trente skills coûtent en contexte trente phrases courtes.

### Ce que le gabarit a rendu possible
Dépôt créé à 15 h 55, PR ouverte par l’agent à 16 h 23, fusionnée à 16 h 29. L’infrastructure était déjà écrite : il ne restait que le métier.
:::full
```stats
34 min | du dépôt créé à la PR fusionnée
42 fichiers | +4 292 lignes, une seule PR
39 tests | tous à travers le vrai protocole
```

<!-- slide bg=paper eyebrow="16 — Publier" spread kicker="Tous les dépôts cités ici sont publics" foot="Apache-2.0 · MIT · Etalab 2.0 — étiquette bêta sur chaque dépôt" -->

## Public, donc auditable — par des gens et par des agents.

### L’IA travaille librement
Code public, données publiques : rien de confidentiel à protéger. N’importe quel modèle peut lire le dépôt, l’auditer, ouvrir des issues et coder des fonctionnalités.
:::
### La valeur se montre
Une URL de démonstration, un README dont chaque sortie a été réellement renvoyée par le serveur : on ne décrit pas le produit, on le fait essayer.
:::
### Les bases s’auditent
Un serveur qui interroge une source en révèle l’état : ce qu’elle contient, ce qui manque, ce qui ne répond pas comme documenté.
:::full

```rows
Coût évité | les précautions qu’impose un dépôt fermé : quel modèle a le droit de lire quoi
Coût accepté | écrire pour être lu : README vérifiés, limites dites, étiquette bêta partout
```

Publier n’a pas été la dernière étape : c’est ce qui a accéléré toutes les autres.

<!-- slide bg=night eyebrow="17 — Travailler avec un agent" kicker="Un brief · des issues · des pull requests" foot="Compte mirlon-agent : collaborateur en écriture · main protégée sur insee-viz-mcp et McpRmes" spread -->

## J’écris le brief.<br>L’agent audite, propose, code.

```flow
1 · humain | Brief | L’intention, le périmètre, la définition de « fini ».
2 · agent | Audit, issues | Il lit le dépôt, le gabarit et la documentation, puis rédige les issues.
3 · humain | Relecture | Les issues sont relues et corrigées avant qu’une ligne soit écrite.
4 · agent | Branche, PR, tests | Une PR par issue ; ruff, pytest sur le vrai protocole.
5 · humain | Revue, fusion | À la mesure de l’enjeu : relue pour un serveur publié, directe pour un POC.
```
:::full
```rows
insee-viz-mcp | 9 issues, 10 PR (#10 à #19) en une soirée — un POC, fusionné sans revue
McpRmes #1 | dire dans chaque description d’outil que RMeS ne contient pas de séries statistiques
McpRmes #2 | quatre outils de catalogue, métadonnées de page, ressource des vocabulaires
mcp_skills #1 | un serveur MCP publiant des Agent Skills sur l’architecture McpSquelette
MCPortal #2 | revue : bornes sur les entrées client, noms de serveur, guide de déploiement
```

L’agent a son propre compte : il n’agit jamais sous mon identité, et tout ce qu’il fait reste lisible dans l’historique public.

<!-- slide bg=paper eyebrow="18 — Le poste de travail de l’agent" kicker="Ce qu’on donne à lire décide de ce qu’il écrit" foot="docs.gofastmcp.com · skills/mcpsquelette · .claude/rules · pytest" -->

## La documentation, servie par le protocole qu’elle décrit.

### 01 · La doc du framework en MCP
FastMCP publie sa documentation derrière un serveur MCP : l’agent lit la référence du framework *dans* le protocole qu’il utilise. Plus de version périmée dans un prompt.

### 02 · Un skill dans le dépôt
Le gabarit livre son `SKILL.md` : quand appeler quel outil, quels pièges. `mcp_skills` publie ces skills comme un serveur.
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

<!-- slide bg=night eyebrow="19 — Auditer les bases" spread kicker="Ce que les serveurs ont appris sur leurs sources" foot="README de McpRmes et McpMelodi · docs/report.md · docs/conformity.md" -->

## Brancher un modèle sur une source, c’est aussi l’auditer.

```rows
RMeS : le périmètre | 711 graphes, 4 476 969 triplets — et presque aucun chiffre, hors populations légales 2010-2016. Désormais écrit dans chaque description d’outil.
RMeS : le moteur | le point SPARQL tourne sous Virtuoso : pas de `TRIM()`. L’erreur du serveur dit quoi écrire à la place.
RMeS : la qualité | deux formes de rapports coexistent — SIMS Eurostat et SIMS-FR Insee — normalisées en une seule liste d’attributs.
Melodi : le catalogue | 163 jeux de données, 31 champs de métadonnées, sans clé — mais pas d’index de recherche publié.
McpDiffusion | huit marqueurs `# Business rule:` : des questions auxquelles seuls les propriétaires des données peuvent répondre.
insee.fr : les figures | 232 figures recensées dans 116 publications : aucune n’est un camembert, 47 % portent quatre séries ou plus.
```

Chaque constat est reproductible par n’importe qui : la source est ouverte, le serveur aussi.

<!-- slide bg=paper eyebrow="20 — Le portefeuille" spread kicker="Neuf mois · une seule grammaire" foot="Mirlon382/* · McpDiffusion et MCPortal sous InseeFrLab" -->

## Ce qui se répète est devenu le socle.

| Couche | Dépôt | Rôle |
|---|---|---|
| Clients | Claude Code, ChatGPT, VS Code, Cursor | le protocole, des deux côtés |
| Passerelles | **MCPortal** · Rust · nov. | une publique et annoncée, une interne à construire |
| Serveurs | **McpRmes** · oct. | le sens — ontologie, sept outils |
| | **McpMelodi** · oct. | la mesure — catalogue, observations |
| Prototypes | **insee-viz-mcp** · nov. | la forme — sept outils, MCP Apps |
| | **mcp_skills** · nov. | les skills — servis en MCP |
| Socle | **McpSquelette** · nov. | ce dont les quatre serveurs sont issus |
| Laboratoire | **McpDiffusion** · mars → août · **mcpgateway** · oct. | là où les erreurs ont été trouvées |

Le POC est resté le laboratoire. Les serveurs de l’automne sont ce qu’on obtient quand on cesse de corriger les erreurs une par une.
