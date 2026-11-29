title: MCP at Insee — from a proof of concept to a portfolio of servers
description: One protocol, one POC, one skeleton, and an agent that opens pull requests.

<!-- slide layout=cover bg=night eyebrow="Model Context Protocol · Insee · November 2026" kicker="15 slides · 15 minutes" meta="mirlon — Insee · November 2026|Sources and repositories at the end" -->

# Giving a model<br>the means to read<br>public data

From the first MCP server to a portfolio of them: the protocol, a proof of concept, a skeleton, and an agent that opens *pull requests*.

<!-- slide bg=paper eyebrow="01 — The problem" spread kicker="N clients × M sources" foot="The protocol does not replace the sources: it replaces the wiring" -->

## Every client speaks its own language.<br>Every source speaks another one.

<figure>
<svg viewBox="0 0 780 430" role="img" aria-label="Four clients wired to three sources">
<text x="0" y="14" class="m">BEFORE — BESPOKE INTEGRATIONS, 12 CONNECTIONS</text>
<line class="ln" x1="180" y1="92" x2="520" y2="120"/><line class="ln" x1="180" y1="92" x2="520" y2="212"/><line class="ln" x1="180" y1="92" x2="520" y2="304"/>
<line class="ln" x1="180" y1="176" x2="520" y2="120"/><line class="ln" x1="180" y1="176" x2="520" y2="212"/><line class="ln" x1="180" y1="176" x2="520" y2="304"/>
<line class="ln" x1="180" y1="260" x2="520" y2="120"/><line class="ln" x1="180" y1="260" x2="520" y2="212"/><line class="ln" x1="180" y1="260" x2="520" y2="304"/>
<line class="ln" x1="180" y1="344" x2="520" y2="120"/><line class="ln" x1="180" y1="344" x2="520" y2="212"/><line class="ln" x1="180" y1="344" x2="520" y2="304"/>
<text x="0" y="98">Claude</text><text x="0" y="182">ChatGPT</text><text x="0" y="266">VS Code</text><text x="0" y="350">Cursor</text>
<text x="536" y="126">insee.fr</text><text x="536" y="218">Melodi</text><text x="536" y="310">RMeS</text>
<text x="0" y="404" class="m">FOUR CLIENTS × THREE SOURCES = TWELVE VOCABULARIES TO KEEP</text>
</svg>
</figure>
:::
<figure>
<svg viewBox="0 0 780 430" role="img" aria-label="Four clients joined through MCP to two servers">
<text x="0" y="14" class="m">AFTER — ONE PROTOCOL, 6 CONNECTIONS</text>
<line class="ln-a" x1="180" y1="92" x2="330" y2="212"/><line class="ln-a" x1="180" y1="176" x2="330" y2="212"/>
<line class="ln-a" x1="180" y1="260" x2="330" y2="212"/><line class="ln-a" x1="180" y1="344" x2="330" y2="212"/>
<rect class="box" x="330" y="186" width="96" height="52"/>
<text x="378" y="218" text-anchor="middle" fill="var(--accent)">MCP</text>
<line class="ln-a" x1="426" y1="212" x2="540" y2="140"/><line class="ln-a" x1="426" y1="212" x2="540" y2="290"/>
<text x="0" y="98">Claude</text><text x="0" y="182">ChatGPT</text><text x="0" y="266">VS Code</text><text x="0" y="350">Cursor</text>
<text x="556" y="146">McpRmes</text><text x="556" y="296">McpMelodi</text>
<text x="0" y="404" class="m">FOUR CLIENTS + TWO SERVERS = SIX CONNECTIONS, ONE CONTRACT</text>
</svg>
</figure>

<!-- slide bg=night eyebrow="02 — The protocol" kicker="JSON-RPC 2.0 · revision 2026-07-28" foot="The same semantics on every transport" spread -->

## Three participants, three primitives, two transports.

<figure>
<svg viewBox="0 0 780 340" role="img" aria-label="Host, clients, servers">
<rect class="box" x="0" y="34" width="330" height="250"/>
<text x="0" y="20" class="m">HOST</text>
<text x="18" y="66" font-size="20">Claude Code</text>
<line class="ln" x1="16" y1="84" x2="314" y2="84"/>
<text x="18" y="122">client 1</text><text x="18" y="166">client 2</text><text x="18" y="210">client 3</text>
<text x="18" y="262" class="m">ONE CONNECTION PER SERVER</text>
<line class="ln-a" x1="330" y1="116" x2="500" y2="80"/><line class="ln-a" x1="330" y1="160" x2="500" y2="166"/><line class="ln-a" x1="330" y1="204" x2="500" y2="252"/>
<rect class="box" x="500" y="56" width="240" height="48"/><text x="516" y="86">server A</text>
<rect class="box" x="500" y="142" width="240" height="48"/><text x="516" y="172">server B</text>
<rect class="box" x="500" y="228" width="240" height="48"/><text x="516" y="258">server C</text>
</svg>
<figcaption>The host is the application; the client is the cable; the server is the socket.</figcaption>
</figure>
:::
**Tools** — functions the model calls. **Resources** — addressable context. **Prompts** — task templates.

**Elicitation** — the server asks the user for a clarification, in the middle of a call.

**Utilities** — progress, cancellation, subscriptions, pagination, caching, typed errors.

```rows
stdio | newline-delimited JSON, inside a subprocess launched by the client
Streamable HTTP | one POST per message to a single endpoint; JSON reply or SSE stream
```

<!-- slide bg=night eyebrow="03 — What changed" kicker="The revision that makes a server deployable" foot="specification 2026-07-28 · modelcontextprotocol.io" -->

## The protocol stopped being a session and became a request.

### Stateless
No more `initialize` handshake: every request carries its version and capabilities in `params._meta`. Discovery happens through `server/discover`.
:::
### Consequence
Several replicas behind a load balancer, with no session affinity. An MCP server becomes an ordinary web service — therefore something you can operate.
:::
### Extensions
**Tasks** (beta) for long-running work, **Skills over MCP** (beta) to ship instructions, **MCP Apps** (stable) for the interface.
:::full

```rows
Before | `initialize` opened a session; the session id then travelled in a header
After | every request is self-contained: version and capabilities in `params._meta`
Effect | a stateless server, so several replicas behind a load balancer — with no affinity
```

Compatibility with initialisation-based versions is handled by era detection, not by a break. And three things I did not have to write, which nonetheless decide whether it ships: authentication, long tasks, display.

<!-- slide bg=paper eyebrow="04 — The first proof of concept" kicker="McpDiffusion · InseeFrLab · 3 August 2026" foot="A label we own: beta, data frozen in July 2026" spread -->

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

Every request carries its version in `params._meta`. The server keeps nothing between two calls.

<!-- slide bg=paper eyebrow="05 — What the POC taught" kicker="55 commits · 107 files · +6,880 / −3,897" foot="docs/report.md — refactor report, branch feat/refacto-clean-archi-2" spread -->

## The code worked.<br>The server did not.

```stats
131 → 0 | “Fixme” markers after review
7 → 31 | configuration variables, typed
23 → 58 | modules named after their responsibility
```

1. **A hidden infrastructure dependency.** Without Elasticsearch, one tool out of eleven answers. The rest fail — and said so badly.
2. **Errors that never reached the client.** `ApiError` does not subclass `TransportError`: the exception crossed the boundary without a message.
3. **One process, twelve tools.** Twelve descriptions in the context window, for questions that need one or two.
4. **One deployment, three trades.** Restarting the server to change the insee.fr scraping couples two unrelated things.

> An MCP server is not a script that exposes functions: it is a service, with its failures and its silences.

<!-- slide bg=night eyebrow="06 — The split" kicker="19 November 2026 · one server, one source" foot="Mirlon382/McpRmes · Mirlon382/McpMelodi · Etalab 2.0" -->

## Splitting is not dividing: it is naming the boundaries.

### McpRmes — meaning
Three tools over the same SPARQL endpoint anyone can query by hand. **711 graphs, 4,476,969 triples**, including 645 quality reports and 42 nomenclatures.

No local dependency: RMeS says what the statistics *mean*. Writes are refused before anything is sent, and a `LIMIT` is appended to queries that have none.

```rows
search_rmes_graphs | which graphs exist, by family
describe_rmes_resource | every property of one URI, in both directions
run_rmes_sparql | everything else, in free SPARQL — bounded
```
:::
### McpMelodi — measurement
Three tools, one of which needs nothing: the public API, keyless. **163 datasets, 31 metadata fields**.

The two search tools are waiting for an Elasticsearch index that is not published yet. Without `ES_HOST`, the server still starts and answers with a message that says exactly what is missing.

```rows
get_melodi_observations | the rows of one dataset, filtered — no index needed
search_melodi_datasets | which dataset covers this topic, and which columns
search_melodi_modalities | the exact code for a modality
```

What was gained: two lifecycles, two failure domains, two tool contexts. What was lost: a question that spans both sources now takes two calls — which an aggregator has to repair.

<!-- slide bg=paper eyebrow="07 — The skeleton" kicker="McpSquelette · 16 November 2026 · “Just the tools.”" foot="Python 3.12 · FastMCP 4 · uv · a single command to start" spread -->

## What had to be written every time, written once.

Four servers later, the same list kept coming back. The skeleton takes it over: you write your models and your tool functions, the rest is already there — and it does not ask you to know the protocol.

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
Container | multi-stage, non-root, healthcheck, pinned uv, reproducible build
Kubernetes | Service, Deployment, Ingress, with the variables that matter
Transports | Streamable HTTP for a deployed server, stdio for a client that launches the process
Quality gates | ruff, pytest that speaks the real protocol, both on every push
```

And a manual for the agent: `skills/mcpsquelette/SKILL.md`, plus `scripts/new_tool.py`, which writes a tool across its four files, with its test. Three of the repositories that follow descend from it; none rewrote its `server.py`.

<!-- slide bg=night eyebrow="08 — The gateway" kicker="MCPortal · InseeFrLab · Rust 1.88 · 12 November 2026" foot="Rust, rustls, rmcp — no system dependency" -->

## Too many servers is a context problem, not a transport problem.

A gateway written in Rust reads a YAML registry and exposes every declared server as **a single server**. Three tools instead of forty:

```rows
search_tools | full-text search (BM25) over the inventory; returns the name and the input schema
call_tool | calls an upstream tool by its full name `{server}_{tool}`, after JSON Schema validation
send_feedback | records a user comment in the logs, label FEEDBACK
```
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

The catalogue is also served as resources — `catalog://servers`, `/domains`, `/guide` — readable without consuming context.
:::full
Transparent relaying (progress, cancellation, multi-turn exchanges) · a failing upstream breaks neither the catalogue nor the other servers · JSON logs, Prometheus metrics, `/health`, `/ready`: deployable as is.

<!-- slide bg=paper eyebrow="09 — DataVizMCP" kicker="insee-viz-mcp · 24 November 2026 · MCP Apps" foot="Every render is audited against the figure it copies — docs/conformity.md" ratio="0.78fr 1.22fr" -->

## A model must not improvise a chart.

Ask a general-purpose model for “a chart” and you get a gradient donut with a truncated axis. This server answers with the forms Insee actually publishes — **232 figures, 116 publications**, counted from the Highcharts specs served as XML on insee.fr.

```rows
Line | 53 figures · 23%
Horizontal bars | 48 · 21% — 14 of them stacked
Columns | 41 · 18% — 12 of them stacked
Map | 40 · 17% — choropleth, and 9 symbol maps
Combo | 18 · 8% — columns + line, second axis
```
:::
<figure>
<img src="assets/figure-barres.png" alt="Insee figure rendered by the server: access time to everyday services">
<figcaption>Rendered by the server — 2.3 to 8.1 minutes depending on the type of commune, with Insee’s editorial block (Lecture / Champ / Source).</figcaption>
</figure>
:::full
The model fills a typed schema; the server renders deterministic SVG. **47% of published figures carry four series or more**, and **none of the 232 is a pie chart**.

<!-- slide bg=paper eyebrow="10 — The portfolio" kicker="Four months, six repositories, one grammar" foot="Mirlon382/* · McpDiffusion and MCPortal under InseeFrLab" spread -->

## What repeats became the foundation.

| Layer | Repository | Role |
|---|---|---|
| Clients | Claude Code, ChatGPT, VS Code, Cursor | the protocol, on both sides |
| Gateway | **MCPortal** · Rust · 12/11 | three tools instead of forty, catalogue as resources |
| Servers | **McpRmes** · 19/11 | meaning — ontology, 711 graphs |
| | **McpMelodi** · 19/11 | measurement — catalogue, observations |
| | **DataVizMCP** · 24/11 | form — seven figures, MCP Apps |
| | **mcp_skills** · 28/11 | the manual — Skills served over MCP |
| Foundation | **McpSquelette** · 16/11 | what the three servers above descend from |
| Sources | rdf.insee.fr · api.insee.fr · insee.fr | what nobody rewrites |

The August proof of concept stayed the laboratory: that is where the errors were found. The November servers are what you get when you stop fixing them one by one.

<!-- slide bg=night eyebrow="11 — Working with an agent" kicker="9 issues · 10 pull requests · 0 merged without review" foot="insee-viz-mcp — 9 closed issues, 10 merged PRs, 96 tests" spread -->

## I write the problem.<br>The agent writes the branch.

DataVizMCP was built that way: nine issues written by hand, ten *pull requests* opened by a dedicated account, one per issue, each merged after review.

```flow
1 · human | Issue | The expected behaviour, the edge cases, the definition of “done”.
2 · agent | Branch | It reads the repository, the skeleton and the framework documentation.
3 · agent | PR + tests | ruff, pytest against the real protocol, one commit per intent.
4 · human | Review | The diff, not the story. What is not tested does not pass.
5 · human | Merge | The signature stays human: it is what commits the institution.
```
:::full
```prs
#10 | feat(style): Insee web palette + measured layout primitives | merged
#11 | feat(series): 9 lines, 8 grouped bars, second axis, log axis | merged
#16 | feat(maps): four ramps, Insee labels, credit, symbol map | merged
#19 | chore: image published on tag, SECURITY, open actions | merged
```
:::
The `mirlon-agent` account is separate, its token limited to the repositories involved: no broad OAuth on the main account.
:::
Never `push` to `main`: a branch, a PR, a review. Branch protection makes the rule enforceable, not merely promised.

<!-- slide bg=paper eyebrow="12 — The agent’s workbench" kicker="What it is given to read decides what it writes" foot="docs.gofastmcp.com · skills/mcpsquelette · .claude/rules · pytest" -->

## Documentation, served by the protocol it describes.

### 01 · The framework docs as MCP
FastMCP publishes its documentation behind an MCP server: the agent reads the framework reference *inside* the protocol it uses. No stale version in a prompt.

### 02 · A manual in the repository
Every repository carries its `SKILL.md`: when to call which tool, which traps. The skeleton ships one; `mcp_skills` publishes it as a server.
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

<!-- slide bg=paper eyebrow="13 — What it changes for an institution" kicker="Three things that will outlive the next framework" foot="McpSquelette · MCPortal · DataVizMCP — all beta, all reversible" -->

## The code gets rewritten.<br>The contract does not.

### What is reused
Not the tools: the error contract, the rate limits, the handshake instructions, the tests that speak the protocol. That is what was extracted into the skeleton.
:::
### What gets published
An MCP server is an editorial product. Saying what it cannot do — beta, July 2026 snapshots, missing index — is a feature, not a confession.
:::
### What stays human
Scope, review, production. The agent proposes a diff; it does not commit the institution that signs it.
:::full

```rows
Cost avoided | rewriting the infrastructure for every source: configuration, logs, limits, container, manifests
Cost accepted | one review per PR, and an agent account to administer like a colleague
```

The question is no longer “can we expose our data to a model?” but “which contract passes review, and who signs it?”.

<!-- slide layout=end bg=night eyebrow="14 — To close" kicker="What the protocol does not standardise" foot="November 2026" -->

# The protocol standardises transport. Not judgement, not production.

Mirlon382/McpRmes · McpMelodi · McpSquelette<br>mcp_skills · insee-viz-mcp · McpPrez<br>InseeFrLab/McpDiffusion · MCPortal
:::
Questions — and if you want a demonstration, the RMeS server answers without a database.

Beta label on every repository; none is an official Insee product.
