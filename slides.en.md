title: Connecting LLMs to Insee — a case study on MCP
description: From McpDiffusion to a portfolio of open MCP servers over Insee’s data.

<!-- slide layout=cover bg=night eyebrow="Model Context Protocol" meta="mirlon — Insee · November 2026" -->

# Connecting LLMs<br>to Insee

A case study on MCP.

<!-- slide bg=night eyebrow="01 — MCP, in one slide" spread kicker="Model Context Protocol" foot="An open standard: the same server serves Claude, ChatGPT or a code editor" -->

## MCP exposes tools that interface with Insee’s data.

<figure>
<svg viewBox="0 0 780 300" role="img" aria-label="A model, an MCP server, Insee’s data">
<rect class="box" x="0" y="96" width="200" height="108"/>
<text x="16" y="130">An LLM</text><text x="16" y="160" class="m">CLAUDE, CHATGPT,</text><text x="16" y="182" class="m">AN EDITOR…</text>
<line class="ln-a" x1="200" y1="150" x2="290" y2="150"/><text x="206" y="134" class="m">CALL</text>
<rect class="box" x="290" y="60" width="200" height="180"/>
<text x="306" y="94">MCP server</text><line class="ln" x1="306" y1="108" x2="474" y2="108"/>
<text x="306" y="140" class="m">TOOL</text><text x="306" y="170" class="m">TOOL</text><text x="306" y="200" class="m">TOOL</text>
<line class="ln-a" x1="490" y1="120" x2="580" y2="96"/><line class="ln-a" x1="490" y1="180" x2="580" y2="204"/>
<rect class="box" x="580" y="70" width="200" height="52"/><text x="596" y="102">Melodi</text>
<rect class="box" x="580" y="178" width="200" height="52"/><text x="596" y="210">RMeS</text>
<text x="580" y="262" class="m">INSEE DATA</text>
</svg>
<figcaption>The model does not read the database: it calls a tool, which queries the source and returns the answer.</figcaption>
</figure>
:::
```rows
The model | receives a question in natural language and picks the tool that can answer it
The tool | a function, described by a name, parameters and one sentence: that is all the model sees of it
The data | stays at Insee: the tool queries the source on demand and returns an up-to-date result
The standard | a server written once works with every client that speaks MCP
```

Everything that follows is a story about tools: which ones to expose, how to split them, how to ship them.

<!-- slide bg=paper eyebrow="02 — The story in six steps" spread kicker="March → November 2026" foot="Made public progressively, starting in August 2026" -->

## One server, then three, then two — and the means to build more.

```flow
1 · March → Aug. | McpDiffusion | One server, three Insee sources, twelve tools: the proof of concept.
2 · September | insee.fr removed | The split into three bricks, then insee.fr dropped: web search does the job as well.
3 · October | Two servers | McpMelodi and McpRmes stand on their own.
4 · Oct. → Nov. | The gateway | mcpgateway in Python, then MCPortal in Rust.
5 · November | McpSquelette | The shared technical base: a bare MCP server, packaged, shippable.
6 · November | Prototypes | insee-viz, an MCP App; mcp_skills, skills served over MCP.
```

> The thread running through it: openness. Since August the repositories have gone public one by one — that is what lets an AI audit, open issues and write code, and lets anyone judge on the evidence.

<!-- slide bg=paper eyebrow="03 — The first proof of concept" kicker="McpDiffusion · March → August 2026 · InseeFrLab" foot="A label we own: beta, data frozen in July 2026" spread -->

## Three Insee sources, one entry point.

An MCP server built on FastMCP, deployed on SSP Cloud, exposing publications, the Melodi catalogue and the RMeS ontology as native tools. **Twelve tools**, one HTTP endpoint.

```rows
insee.fr | 5 tools — home page, publications, rapid releases, key figures; reads public HTML
Melodi | 3 tools — catalogue, modalities, observations; REST + Elasticsearch
RMeS | 3 tools — named graphs, resource description, free SPARQL
+ extras | `send_feedback` — the only write in the system, and it never touches the data
```

`https://mcpdiffusion.lab.sspcloud.fr/mcp` — a Docker image on every merge, three Kubernetes manifests, Elasticsearch restored from a snapshot.
:::
```json
# tools/call — the model queries the ontology
{"jsonrpc":"2.0","id":7,
 "method":"tools/call",
 "params":{
   "name":"search_rmes_graphs",
   "arguments":{"graph_category":"nomenclatures"}}}

# 42 graphs: naf2025, cpfr21, coicop2018…
```

The model gets neither a URL nor API documentation: a tool name, an input schema, a description.

<!-- slide bg=paper eyebrow="04 — What the POC taught" kicker="McpDiffusion · March → August 2026" foot="docs/report.md — McpDiffusion refactor report" spread -->

## The code worked.<br>The server did not.

### Dependencies
Three sources in a single process: the same image, the same deployment, the same restart.

Elasticsearch only serves the insee.fr and Melodi searches. RMeS needs none of it — and depended on it anyway.
:::
### Redundancies
Twelve tool descriptions loaded into every conversation, for questions that need one or two.

Five insee.fr tools redoing what the client’s web search already does.
:::full

> The rest of the story comes down to two moves: cut the dependencies, remove the redundancies.

<!-- slide bg=night eyebrow="05 — The split" spread kicker="September 2026 · 112 files, no tool renamed" foot="docs/proposal-split-3-servers.md · commit 3c7c92b" -->

## Three bricks, each usable alone, all of them composable.

```rows
Same connector | HTTP MCP, same handshake, same error codes, same log format, same health route
No shared state | its own process, port, environment, rate-limit bucket and failure domain
Honest dependencies | a brick declares only what it uses: RMeS no longer ships Elasticsearch
Any subset | one, two or three bricks — and the old all-in-one, now an assembly
Knows no sibling | a brick never imports another; cross-brick routing moves to the gateway
Own instructions | the handshake text is written per brick
```
:::
```text
packages/
  core/      create_server(), settings,
             errors, logging, /health
  insee/     5 tools — insee.fr
  melodi/    3 tools
  rmes/      3 tools — no Elasticsearch

src/mcpdiffusion/   the aggregate: mounts all three,
                    11 tools, names unchanged
bricks.yaml         one source for compose,
                    the .env files and the registry
```

The user-feedback tool leaves the aggregate: 12 → 11 tools. One `SKILL.md` per brick.

<!-- slide bg=paper eyebrow="06 — Removing insee.fr" spread kicker="September 2026 · an observation from use, not a benchmark" foot="InseeFrLab/McpDiffusion · PR #11 “Clean mcp from insee tools”" -->

## Sometimes the best tool is the one you delete.

### What the brick cost
Five tools, an Elasticsearch index of publications to keep fresh, and a scraper of public HTML — `trafilatura`, `bs4` — that breaks whenever the page changes.
:::
### What the client already does
Finding a publication on insee.fr and reading it: the web search built into clients does it as well, often better, with nothing for us to maintain.
:::
### What remains
What web search cannot do: observations filtered by modality code (Melodi), metadata queried in SPARQL (RMeS).
:::full

> An MCP tool earns its place where it beats what the client already has. Anywhere else it is context spent and code to maintain.

Five tools out of twelve gone: the portfolio narrows to two servers.

<!-- slide bg=night eyebrow="07 — Two servers" spread kicker="October 2026 · one repository per source" foot="Mirlon382/McpRmes · Mirlon382/McpMelodi · Etalab 2.0 licence" -->

## One server per source, one contract per server.

### McpRmes — meaning
**Seven read-only tools**, 94 tests. Four ask the questions a model would write badly in SPARQL; three give raw access.

```rows
Questions | `search_concepts`, `describe_scheme`, `walk_hierarchy`, `get_quality_report`
Raw access | `search_rmes_graphs`, `describe_rmes_resource`, `run_rmes_sparql`
Guard rails | writes and `SERVICE` refused before anything is sent; `LIMIT` appended and reported; pagination
Context | the vocabulary table is a resource, `rmes://vocabularies`: paid for only when writing SPARQL
```
:::
### McpMelodi — measurement
**Three read-only tools**, 32 tests. One of them needs nothing: the public API, keyless.

```rows
No index | `get_melodi_observations` — the rows of one dataset, filtered
With index | `search_melodi_datasets`, `search_melodi_modalities` — an Elasticsearch index not published yet
Degradation | without `ES_HOST` the server starts and answers with a message that says exactly what is missing
```
:::full
Gained: two lifecycles, two failure domains, two tool contexts. Lost: a question that spans both sources now needs two servers — which a gateway has to repair.

<!-- slide bg=paper eyebrow="08 — The gateway idea" spread kicker="mcpgateway · Python · October 2026" foot="Mirlon382/mcpgateway — the prototype that validated the idea" -->

## Too many servers is a context problem, not a transport problem.

### The problem
Every MCP server adds its tool descriptions to the model’s context, and one more address to configure in every client.

Splitting McpDiffusion makes it worse: more servers, and nobody left to say which one answers which question.
:::
### The idea
A single entry point in front of all the servers.

```rows
Without a gateway | one address per server; every tool of every server in the context
With one | a single address; the model searches for the tool it needs, then calls it
Adding a server | one line in a registry — no client to reconfigure
Routing | a guide says which source answers which kind of question
```
:::full
A prototype in Python, mcpgateway, was enough to validate the idea. What remained: deciding for whom, and what to write it in.

<!-- slide bg=night eyebrow="09 — Two gateways" spread kicker="One external use, one internal use" foot="MCPortal V1: no authentication (ADR-0005) · issue #8: authenticated servers" -->

## One gateway we advertise, one gateway we keep.

### Public — advertised
The entry point we communicate outside: Insee’s MCP servers, and those of other administrations.

```rows
For whom | anyone with an MCP client: Claude, ChatGPT, an editor
Upstreams | the Insee servers — and IGN, already federated in the demo
Data | public, read-only
Status | running as a demo: mcportal.lab.sspcloud.fr/mcp
```
:::
### Internal — to be built
The entry point for Insee staff: exposing resources and tools to data scientists and IT.

```rows
For whom | Insee’s data scientists and IT engineers
Upstreams | internal servers, declared in the registry by each team
Data | what does not leave the building: it needs authentication
Status | planned; V1 authenticates neither callers nor upstreams
```
:::full
Adding a server to either one is a line of YAML: the question “where do I publish my MCP?” finally has an answer.

<!-- slide bg=paper eyebrow="10 — MCPortal" kicker="InseeFrLab/MCPortal · Rust 1.88 · November 2026" foot="rmcp, rustls, bm25 — no system dependency · 9 ADRs · 46 tests" -->

## Rewritten in Rust, for performance and safety.

The gateway reads the registry and exposes every declared server as **a single server** — three tools instead of forty:

```rows
search_tools | full-text search (BM25) over the inventory; returns the name and the input schema
call_tool | calls an upstream tool by its full name `{server}_{tool}`, after JSON Schema validation
send_feedback | records a user comment in the logs, label FEEDBACK
```

The catalogue is served as resources — `catalog://servers`, `/domains`, `/guide` — readable without consuming context.
:::
<figure>
<svg viewBox="0 0 780 300" role="img" aria-label="Client, gateway, three upstream servers">
<rect class="box" x="0" y="112" width="190" height="56"/><text x="14" y="146">Claude Code</text>
<line class="ln-a" x1="190" y1="140" x2="300" y2="140"/><text x="198" y="124" class="m">HTTP</text>
<rect class="box" x="300" y="76" width="180" height="128"/>
<text x="316" y="104">MCPortal</text><text x="316" y="132" class="m">YAML REGISTRY</text><text x="316" y="158" class="m">STATELESS</text><text x="316" y="184" class="m">3 TOOLS</text>
<line class="ln" x1="480" y1="104" x2="580" y2="70"/><line class="ln" x1="480" y1="140" x2="580" y2="146"/><line class="ln" x1="480" y1="176" x2="580" y2="222"/>
<text x="596" y="74">insee</text><text x="596" y="150">melodi</text><text x="596" y="226">geodata</text>
<text x="300" y="246" class="m">UPSTREAM HEALTH</text>
<text x="300" y="266" class="m">BOUNDED CONCURRENCY · METRICS</text>
</svg>
<figcaption>Demo: mcportal.lab.sspcloud.fr/mcp, Insee and IGN data. Protocol 2026-07-28, and earlier clients.</figcaption>
</figure>
:::full
```stats
≈ 0.9 ms | measured overhead per relayed call
3,400 | lines of Rust
0 | sessions: several replicas, no affinity
```

Transparent relaying (progress, cancellation, multi-turn exchanges) · a failing upstream breaks neither the catalogue nor the other servers · JSON logs, Prometheus metrics, `/health`, `/ready`.

<!-- slide bg=night eyebrow="11 — Exploring" kicker="72 labelled intents · catalogues of 22 to 1,200 tools" foot="mcpgateway · bench/REPORT.md · branch feat/clef-search — one annotator, generated distractors" ratio="0.9fr 1.1fr" -->

## Trying out decision models and classifiers to pick the right tool.
:::full
```stats
74.2% → 95.5% | top-1 at 22 tools, BM25 → model
< 1 ms → 1.0 s | latency per search
5 to 7 / 72 | queries with no result at all under BM25
```
:::
BM25 does not degrade with catalogue size: it fails on the **type of query**. Acronyms and paraphrases share no word with the descriptions.

The model — clef-flash 9B, local, on a 16 GB GPU — costs about 45 ms per tool in the catalogue, on every search.
:::
| Query type, 250 tools | BM25 | Decision model |
|---|---|---|
| Exact vocabulary | 100% | 100% |
| Paraphrase | 65% | 95% |
| Acronym, out of vocabulary | 30% | 70% |
| Ambiguity between sibling tools | 62% | 100% |
| Query in English | 75% | 100% |
:::full
**The report’s verdict:** keep the model, but behind a facet filter — the client names the domain, the gateway shortlists 20 to 60 tools, the model ranks them. MCPortal serves BM25 today (ADR-0006).

<!-- slide bg=paper eyebrow="12 — The shared base" kicker="McpSquelette · November 2026 · “Just the tools.”" foot="Python 3.12 · FastMCP 4 · uv · a single command to start" spread -->

## What had to be written every time, written once.

MCP projects are multiplying, inside and outside, and the same list comes back with every server. The skeleton takes it over: you write your models and your tool functions — without having to know the protocol.

```rows
Configuration | one typed class, read from the environment or a `.env`
Logging | one line per event, level from the environment, request and tool middleware
Rate limiting | sliding window per client address, 100 req/min by default
Error contract | one exception type whose message actually reaches the caller, with codes
Hosts and origins | `Host` and `Origin` checks against an allow-list
```
:::
```rows
Lifespan | one HTTP client and one state store, opened at startup, closed at shutdown
Instructions | the handshake text, and your docstrings as tool descriptions
Transports | Streamable HTTP for a deployed server, stdio for a client that launches the process
Quality gates | ruff, pytest that speaks the real protocol, both on every push
Agent guide | `skills/mcpsquelette/SKILL.md`: how to add a tool correctly
```

McpRmes and McpMelodi are built on it; so are insee-viz and mcp_skills. None rewrote its `server.py`.

<!-- slide bg=night eyebrow="13 — Package and ship" kicker="From clone to cluster" foot="scripts/rename.py · scripts/new_tool.py · Dockerfile · k8s/manifest.yaml · .github/workflows/ci.yml" spread -->

## A standard server ships like a standard server.

```flow
1 · clone | `git clone`, `uv sync` | Python 3.12 and uv: nothing else to install.
2 · name | `rename.py` | Package, distribution, container command, test imports.
3 · write | `new_tool.py` | Models, function, protocol test, registration: four files.
4 · check | ruff, pytest | The tests call the tool through a real `fastmcp.Client`.
5 · package | `docker build` | Multi-stage, non-root, `uv sync --locked`. CI waits for the healthcheck.
6 · ship | `kubectl apply` | Service, Deployment, Ingress, with the variables that matter.
```

```text
client → Host/Origin → ErrorHandling → RateLimit → Timing → Logging → your tool
```

The same middleware chain in every server, hence the same logs, the same error codes and the same manifest: what is standard to write becomes standard to operate.

<!-- slide bg=paper eyebrow="14 — Prototype: insee-viz" kicker="insee-viz-mcp · November 2026 · MCP Apps" foot="Mirlon382/insee-viz-mcp · seven tools · 96 tests · a POC, not a product" ratio="0.78fr 1.22fr" -->

## One use case, one prototype — in the time of a commute.

A stated need: Insee-style figures, right inside the conversation. The prototype answers it on the fly, written while travelling.

```rows
The base | McpSquelette: nothing to rewrite, only the tools
The build | 9 issues, 10 PRs, 96 tests — in one evening, by the agent
The status | a POC: ordinary code on the skeleton, merged without review
The guard rail | a census of 232 published figures: none is a pie chart, and the server refuses one
```
:::
<figure>
<img src="assets/figure-barres.png" alt="Insee figure rendered by the server: access time to everyday services">
<figcaption>Rendered by the server — an Insee-style figure, with the editorial block (Lecture / Champ / Source).</figcaption>
</figure>
:::full
A public repository can be worked on from anywhere, with any agent: that is what makes a prototype between two stations possible.

<!-- slide bg=night eyebrow="15 — Prototype: mcp_skills" spread kicker="mcp_skills · November 2026 · Skills over MCP" foot="Mirlon382/mcp_skills · four read-only tools · MIT licence" -->

## One copy of the skills, served to every agent.

A *skill* is a folder: a `SKILL.md` and the files it points to. Instead of one copy per laptop, the skills live in a repository, ship in an image, and every agent reads the same version.

```rows
`tools/call` | four tools for any client: `skills_list`, `skill_search`, `skill_load`, `skill_read_file`
`resources/read` | every file as `skill://…`, with a manifest of sizes and SHA-256 digests
`skills/list` | the Skills extension: the catalogue, without downloading anything
```
:::
### Progressive disclosure
Metadata first, then the instructions, then one file at a time. Thirty skills cost about thirty short sentences of context.

### What the skeleton made possible
Repository created at 15:55, PR opened by the agent at 16:23, merged at 16:29. The infrastructure was already written: only the domain logic was left.
:::full
```stats
34 min | from repository created to PR merged
42 files | +4,292 lines, a single PR
39 tests | all through the real protocol
```

<!-- slide bg=paper eyebrow="16 — Going public" spread kicker="Every repository named here is public" foot="Apache-2.0 · MIT · Etalab 2.0 — beta label on every repository" -->

## Public, therefore auditable — by people and by agents.

### AI works freely
Public code, public data: nothing confidential to protect. Any model can read the repository, audit it, open issues and write features.
:::
### The value shows
A demo URL, a README where every output was actually returned by the server: we do not describe the product, we let people try it.
:::
### The databases get audited
A server that queries a source reveals its state: what it holds, what is missing, what does not answer as documented.
:::full

```rows
Cost avoided | the precautions a closed repository imposes: which model may read what
Cost accepted | writing to be read: verified READMEs, stated limits, a beta label everywhere
```

Going public was not the last step: it is what sped up all the others.

<!-- slide bg=night eyebrow="17 — Working with an agent" kicker="A brief · issues · pull requests" foot="mirlon-agent account: write collaborator · main protected on insee-viz-mcp and McpRmes" spread -->

## I write the brief.<br>The agent audits, proposes, codes.

```flow
1 · human | Brief | The intent, the scope, the definition of “done”.
2 · agent | Audit, issues | It reads the repository, the skeleton and the docs, then drafts the issues.
3 · human | Proofread | The issues are reviewed and corrected before a line is written.
4 · agent | Branch, PR, tests | One PR per issue; ruff, pytest against the real protocol.
5 · human | Review, merge | Scaled to the stakes: reviewed for a published server, direct for a POC.
```
:::full
```rows
insee-viz-mcp | 9 issues, 10 PRs (#10 to #19) in one evening — a POC, merged without review
McpRmes #1 | say in every tool description that RMeS holds no statistical series
McpRmes #2 | four catalogue tools, page metadata, a vocabularies resource
mcp_skills #1 | an MCP server publishing Agent Skills on the McpSquelette architecture
MCPortal #2 | review: bounds on client-controlled values, server names, deployment guide
```

The agent has its own account: it never acts under my identity, and everything it does stays readable in the public history.

<!-- slide bg=paper eyebrow="18 — The agent’s workbench" kicker="What it is given to read decides what it writes" foot="docs.gofastmcp.com · skills/mcpsquelette · .claude/rules · pytest" -->

## Documentation, served by the protocol it describes.

### 01 · The framework docs as MCP
FastMCP publishes its documentation behind an MCP server: the agent reads the framework reference *inside* the protocol it uses. No stale version in a prompt.

### 02 · A skill in the repository
The skeleton ships its `SKILL.md`: when to call which tool, which traps. `mcp_skills` publishes such skills as a server.
:::
### 03 · Enforceable rules
`.claude/rules/`: errors, logging, Python, git. Short, checkable, versioned with the code they govern.

### 04 · A CI that speaks the protocol
The tests mount a real FastMCP client and call the tools. A broken schema fails in continuous integration, not in the demo.

```python
# what the agent must write — and nothing else
@mcp.tool
async def search_rmes_graphs(
    graph_category: str | None = None,
    store: RmesStore = Depends(get_store),
) -> GraphList: ...
```
:::full
Injected dependencies do not appear in the schema the model sees: the tool exposes what it needs, not what it uses.

<!-- slide bg=night eyebrow="19 — Auditing the databases" spread kicker="What the servers learned about their sources" foot="McpRmes and McpMelodi READMEs · docs/report.md · docs/conformity.md" -->

## Plugging a model into a source also audits it.

```rows
RMeS: scope | 711 graphs, 4,476,969 triples — and almost no figures, apart from legal populations 2010-2016. Now stated in every tool description.
RMeS: engine | the SPARQL endpoint runs Virtuoso: no `TRIM()`. The server’s error says what to write instead.
RMeS: quality | two shapes of quality report coexist — Eurostat SIMS and Insee SIMS-FR — normalised into one attribute list.
Melodi: catalogue | 163 datasets, 31 metadata fields, keyless — but no published search index.
McpDiffusion | eight `# Business rule:` markers: questions only the data owners can answer.
insee.fr: figures | a census of 232 figures in 116 publications: none is a pie chart, 47% carry four series or more.
```

Anyone can reproduce each finding: the source is open, and so is the server.

<!-- slide bg=paper eyebrow="20 — The portfolio" kicker="Nine months · one grammar" foot="Mirlon382/* · McpDiffusion and MCPortal under InseeFrLab" spread -->

## What repeats became the foundation.

| Layer | Repository | Role |
|---|---|---|
| Clients | Claude Code, ChatGPT, VS Code, Cursor | the protocol, on both sides |
| Gateways | **MCPortal** · Rust · Nov. | one public and advertised, one internal to be built |
| Servers | **McpRmes** · Oct. | meaning — ontology, seven tools |
| | **McpMelodi** · Oct. | measurement — catalogue, observations |
| Prototypes | **insee-viz-mcp** · Nov. | form — seven tools, MCP Apps |
| | **mcp_skills** · Nov. | skills — served over MCP |
| Foundation | **McpSquelette** · Nov. | what the four servers are built on |
| Laboratory | **McpDiffusion** · March → Aug. · **mcpgateway** · Oct. | where the errors were found |

The proof of concept stayed the laboratory. The autumn servers are what you get when you stop fixing the errors one by one.
