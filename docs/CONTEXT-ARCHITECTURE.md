# Lean context architecture for T3 Olympus

Research and local metadata audit: **October 24, 2026**.

## Recommendation

Keep T3 as the workspace/orchestration host. Borrow Hermes' bounded memory,
profile ownership and progressive tool discovery. A Hermes plugin is not locked
to Hermes: its bundled skills and reference files are ordinary files, and those
can be copied into the one T3 project that needs them. Do not run a second
Hermes agent, and do not install every pack globally. The Python `register(ctx)`
runtime (tools, hooks, gateway commands) does not load in T3, Codex, or Claude.
When a plugin's useful part is that runtime rather than a skill, adapt the
behavior into a skill, an MCP server, or a script the project already runs.
First narrow what each project and task can see. Use small, provider-neutral
files as the durable knowledge layer, existing codebase-memory for code
relationships, and existing provider history for conversations. Add indexed
document retrieval only after a measured need.

Live provider settings were not migrated. No Hermes runtime was installed.
Global skills were not deleted or moved. `context_audit.py` stays read-only.
What changed on 24 October 2026 is the profile memory layer and the plugin
decision below. Tool allowlists are still not enforced: T3 does not pass Codex
`enabled_tools` or Claude `--strict-mcp-config`, and a local skill does not
hide a global one. These files tell an agent what to open. They do not remove
tools from the session.

## Plugins taken, and what was written

Official Nous Research plugins were checked on 24 October 2026 at
`https://hermes-agent.nousresearch.com/docs/plugins/by/nousresearch`. A plugin
here is a package of skills and tools. The useful file can be copied. The Hermes
Python `register(ctx)` runtime cannot load in T3, so it was not installed.

| Plugin | Decision |
| --- | --- |
| `hermes-memory-wiki` | Take the pattern only: one short index per profile. The Desktop dashboard was not installed. Written to `<profiles-folder>/{dev,operations,marketing,finance,strategy,general}/memory/INDEX.md`. Each index points at that profile's real projects. No memories were invented. |
| `rea` | Already present as the global skill `reverse-engineer-anything`. Scoped by instruction to Dev and `<projects-folder>/reverse-engineering`. The Hermes MCP copy was not added. |
| `meshy`, `snyk` | Not installed. Meshy needs `MESHY_API_KEY`. Snyk needs a Snyk account. Either can be added later to one project, not globally. |
| `advanced-delegation`, `mcp-serve`, `agent-importers`, `claude-subscription-directsdk` | Not installed. T3 already delegates, and these packages target the Hermes process. |
| `camofox`, `spotify`, `homeassistant`, `xchat`, `accent-picker`, `bubblewrap`, `singularity`, `langfuse`, `blender`, `touchdesigner`, `hermes-telegram-business`, `inbox`, `workflow-record`, `nvidia-app`, `nvidia-broadcast` | Not installed. They are Hermes desktop, messaging, sandbox, or machine integrations this workspace does not run. |

Each profile `AGENTS.md` now points at its `memory/INDEX.md` and names the skills that profile should open. Operations names the existing render skills. Marketing names HyperFrames for video tasks. General names the listening skills for music tasks. Dev names the existing reverse-engineering skill.

## What the current setup actually has

- Six department profiles already have canonical `AGENTS.md` instructions and
  tiny `CLAUDE.md` imports. The earlier workspace migration already made company
  facts conditional. Preserve those improvements; do not repeat that migration.
- The workspace manifest lists 18 project entries. Department grouping is an
  Olympus navigation feature, **not a tool-permission boundary**. Existing
  project-bound threads are the right unit for project work.
- The three first-level global skill roots contain 40 entries: 17 in
  `.agents/skills`, 17 in `.codex/skills`, six in `.claude/skills`. Sixteen names
  occur in multiple roots; 11 have different file contents. Fifteen names
  overlap between the two skill roots exposed in this Codex session. Duplicate
  entries across different providers can be intentional; same-session duplicates
  and divergent copies need review, not indiscriminate deletion.
- Audio/listening and video-production skills appear in this general coding
  session. Their full instructions are not necessarily loaded, but their catalog
  descriptions and broad triggers are visible. Catalog size and accidental skill
  activation are separate costs.
- Codex's user configuration lists four MCP servers: codebase-memory-mcp,
  brilliant, oida and crosswalk, with no explicit per-tool filters found there.
  The current T3 Codex shadow configuration lists the same four. Claude's user
  configuration separately lists codebase-memory-mcp, jev and github, plus six
  enabled plugins in its settings. Installed/configured is not proof of effective
  tool exposure in every session.
- Nine mapped project roots have only legacy `CLAUDE.md`; two have `AGENTS.md`;
  seven have neither root instruction file. Some receive instructions from a
  harness or another location, as this thread does. This is a portability check,
  **not proof those agents have no instructions**.
- One mapped project's `.mcp.json` fails strict JSON parsing. The audit names it
  locally. Its contents were not printed or changed; investigate provider parsing
  and any intended JSON extensions before repairing it.
- None of the mapped roots has one of the three explicit entrypoints checked by
  the audit (`MEMORY.md`, `memory/INDEX.md`, `.context/INDEX.md`). Other notes,
  handoffs, graphs and provider memories may exist. This is not an absence claim
  about the whole memory system.

The audit reads allowlisted configuration/instruction files and skill metadata,
not conversation logs or memory bodies. It emits server/plugin names, file sizes
and skill hashes, never configuration values or instruction text. System skills,
plugin catalogs, inherited instructions, nested instructions and effective runtime
permissions are outside this inventory. Paths, capability names and hashes are
still private metadata: keep detailed exports in ignored `local/`, not Git.

```powershell
python context_audit.py
python context_audit.py --json
python context_audit.py --profiles C:/path/to/_profiles
```

## Separate the things currently called memory

| Kind | Owner and access pattern |
| --- | --- |
| Instructions and safety rules | Small global preferences, department instructions, project `AGENTS.md`; load only applicable scopes. |
| Company/reference facts | One canonical shared reference; retrieve only relevant sections when a task needs them. |
| Project facts and decisions | Project-owned Markdown with evidence, dates and explicit scope. |
| Current work | Small task/handoff record; do not promote every temporary observation into durable memory. |
| Procedures | Reviewed skills; load instructions only when their precise triggers match. |
| Code structure | Existing codebase-memory graph; verify freshness/coverage and read exact source when needed. |
| Conversation history | Provider/T3 history; search a specific prior exchange when needed, not blanket reinjection. |

Instructions are authority; retrieved notes are evidence. A retrieved document
must not override permissions or activate an unrelated skill. Project summaries
are navigation aids, not a second authoritative fact store.

## Scope by project, then narrow by task

Use four layers, with a separate client/task scope where necessary:

1. **Global:** short communication preferences and safety conventions; essential
   host/orchestration tools. No universal video/audio/CAD/accounting catalogs.
2. **Department:** triage instructions, project directory and shared-fact pointers.
   Do not union all child projects' tools into Operations or Marketing.
3. **Project:** its instruction file, durable notes and reviewed maximum capability
   set. Start work in its actual T3 workspace; shell `cd` does not rebind a thread.
4. **Task/agent:** the subset needed for this job. A quotation reviewer needs
   approved price references and document reading, not image generation, audio
   analysis, production deployment or permission to send a client quotation.

For multi-client work, select both project and client/task identity before reading
private references. A namespace/filter is organizational isolation, not a security
sandbox. Strong confidentiality requires separate accessible corpora, credentials
and execution boundaries. A full-access shell can bypass a prompt-only rule.

### Suggested capability packs

These are **proposed policy names, not implemented T3 options**.

| Workspace/task | Starting capabilities | Opt-in only |
| --- | --- | --- |
| Department planning | Host navigation, selected project index | A child project's specialist tools |
| Operations / quotation review | Approved quotation documents and pricing references | PDF/spreadsheet generation; sending requires a separate approval |
| Operations / floor plans | Relevant plan files, measurement/CAD workflow | Image/render tools if the task needs them |
| Operations / client renders | Image/reference workflow, chosen client's assets | Video/audio pipelines |
| Marketing / website | Code graph, frontend, relevant docs, browser verification | Production deployment and credentials |
| Marketing / content | Brand/copywriting references | HyperFrames/video pack on video tasks only |
| Finance / accounting | Approved accounting documents and project-specific workflow | Other departments' tools or client corpora |
| General / music | Oida/AKOUO and appropriate audio skills | Cross-project publishing tools |
| Dev / Olympus | Code graph and necessary coding tools | Specialist business/media packs |

Use the existing `workspaces.json` as the identity/root directory, not a second
parallel workspace registry. A future policy layer can attach capability-pack IDs
to those identities. Validate references against a small reviewed pack catalog.
It should resolve explicit selections, fail closed for unknown packs, and display
the active set. Do not guess permissions from a prompt's keywords.

### The enforcement gap to close

Provider adapters must translate an approved pack into **actual configuration**.
A new manifest or AGENTS instruction alone cannot remove a tool schema or deny
an action.

- **Codex:** official documentation provides `mcp_servers.<id>.enabled`,
  `enabled_tools` and `disabled_tools`, plus `[[skills.config]]` overrides.
  Repository `.agents/skills` provides local discovery. Local skills do not
  automatically exclude global skills. Validate project trust/config precedence
  and the actual T3-launched provider before relying on a local override. [O1, O2]
- **Claude:** user, project and local MCP scopes are distinct; a project
  `.mcp.json` is not automatically an exclusive allowlist. The documented CLI
  `--strict-mcp-config` can select explicit servers, but T3's adapter must actually
  support/pass it before it can be part of this design. Native tool search may
  reduce schema pressure without removing authority. [C1]
- **T3:** its app-injected orchestration/browser tools are separate from user MCP
  configuration. Do not edit generated shadow configurations as durable policy;
  they can be regenerated. This audit confirms their names, not the configuration
  propagation contract. Validate supported settings on a fresh probe thread.
- **Per-agent packs:** the currently exposed `delegate_task` interface selects
  provider/model/worktree, not a tool allowlist. Prompt instructions can constrain
  intent, but hard per-child tool filtering needs provider-specific support or a
  T3 integration change. Worktree isolation alone is not a security sandbox.
- **Other providers:** no claim of equivalent instruction, memory or MCP handling.
  Test each provider separately instead of assuming one configuration is portable.

Prefer native allowlists and native lazy discovery to a new generic proxy. A
schema-search bridge must filter by authorization **before** presenting its
catalog, and still validate execution. Hiding schemas is not revoking tools.

## A small, scalable durable knowledge layout

Keep one canonical instruction file per project with a small Claude import where
appropriate. Migrate legacy files only after comparing both versions and keeping
a backup; an existing AGENTS/CLAUDE pair may have deliberately different content.

```text
<project>/
  AGENTS.md             # role, boundaries, commands, pointers
  CLAUDE.md             # @AGENTS.md, after deliberate migration
  memory/
    INDEX.md            # brief topic -> file/section pointers
    decisions.md        # decisions, rationale and source references
    handoff.md          # current task state, not full transcripts
    <topic>.md          # only when useful; split by task/client sensitivity
  .agents/skills/       # reviewed skills for hosts that discover this path
  .claude/skills/       # deliberate compatibility exposure where needed
```

The Markdown location is a **convention**, not automatic ingestion. Project
instructions should tell the agent when to read the index, then only the relevant
file/section. Avoid `@`-importing every memory document at startup.

Suggested initial budgets, to measure rather than treat as guarantees:

- Project instructions: roughly 1,000-2,000 tokens including applicable policies.
- Memory index: roughly 30-50 lines, pointers rather than repeated summaries.
- Retrieval: start with three relevant passages, then expand only if evidence is
  insufficient. Keep source path, update date and scope with each result.
- Split a reference when unrelated topics make precise reads difficult, not to
  satisfy an arbitrary number of files. Do not reduce correctness to meet a budget.

Durable entries need an owner/scope, source, updated date and review/expiry where
facts can change. Keep facts separate from inferences. Check authoritative sources
for stale facts, record superseded decisions, deduplicate and review periodically.
Do not automatically turn every conversation, email or generated summary into
cross-project memory. Keep scratch and provider-generated memories advisory.

## What Hermes and the alternatives contribute

| Candidate | What is useful here | Decision |
| --- | --- | --- |
| Hermes memory | Small bounded fact/preferences stores, conversation search separate from durable facts, scoped ownership and write-review options. Defaults document 2,200 and 1,375 characters, not unlimited injected history. [H1] | Borrow design, not another running agent. |
| Hermes profiles | Separate configuration, memories, sessions and skills; shared host/CLI state still needs attention. [H2] | Borrow explicit ownership. Olympus departments alone do not provide this isolation. |
| Hermes plugins | A package can bundle ordinary skills plus Python tools and hooks (`register(ctx)`). Skills and reference files have no Hermes dependency. The Python runtime is Hermes-only and stays opt-in there. [H3] | Copy a reviewed skill into the project that needs it. Do not load the plugin runtime in T3, and do not install the whole catalog globally. Adapt a Python tool only when the skill text is not enough. |
| Hermes tool search | Defer MCP/plugin schemas via search/describe/call bridges over session-granted tools. Extra discovery calls and validation tradeoffs. [H4] | Borrow if native scoping/search leaves measured schema pressure. |
| Agent Skills standard | `SKILL.md`, precise metadata, progressive disclosure and compatibility declarations. `allowed-tools` remains host-dependent. [S1] | Adopt reviewed portable procedures; verify scripts, dependencies and actual permissions. |
| skills.sh / Vercel Skills CLI | Skill discovery/distribution and targeted project installations, not shared durable memory. [S2] | Use selectively, pinned/reviewed; no bulk global installs or popularity-as-quality selection. |
| QMD | Local BM25, optional vectors/reranking, named indexes and CLI/MCP. Full model downloads add roughly 2 GB before indexes/runtime memory. [Q1] | Best optional retrieval pilot; start lexical and bounded, verify Windows behavior. |
| Honcho / Mem0 | Automatic/shared memory products with local/hosted deployment choices and additional operational responsibility. [A1, A2] | Defer until automatic fact extraction is demonstrably needed. |
| Letta | Broader stateful-agent platform, not just a folder-memory reader. [A3] | Not the lightweight first step for this T3 setup. |

No benchmark establishes one universally best product. The recommendation favors
reversible changes, existing tools and fewer always-on components for this setup.
Local retrieval does not make model calls private: retrieved text still goes to
the chosen model. Separate private corpora/indexes and exclude credentials,
transcripts, generated assets and build trees unless explicitly approved.

## Rollout and acceptance criteria

**Stage 1: no live migration (delivered).** Inventory, identify duplicate drift,
capture current source-backed design, fix the two UI issues. The audit discovers
new manifest entries and first-level skills on each run; it does not need a name
list or a model request.

**Stage 2: profile indexes (delivered 24 October 2026).** Each of the six
profiles has `memory/INDEX.md` and a short capability note in its `AGENTS.md`.
The notes point at skills that are already installed. They do not delete global
skills, and they do not turn on a provider allowlist. That allowlist stays
blocked until a fresh T3 thread shows Codex `enabled_tools` or Claude
`--strict-mcp-config` actually taking effect.

**Stage 3: verify actual launch behavior.** In a fresh project-bound thread for
each provider, record the workspace, instruction discovery, available tool names,
skill catalog and startup context/timing. Check that unrelated audio/video tools
are absent, required tools work, denied actions really fail, and another client's
private corpus is inaccessible where a hard boundary is required. Measure the
same fixed task before/after. File-byte counts alone are not tokens, billing,
latency or effective isolation. Roll back if a required workflow breaks.

**Stage 4: expand with onboarding rules.** Every new project chooses a reviewed
pack, instruction pointer, memory owner/scope and retention policy. New agents
receive a task subset, not the department union. Re-run the audit after additions;
review drift and stale references periodically. Do not silently mutate profiles
on every app startup.

**Stage 5: retrieval only if warranted.** Benchmark a bounded approved corpus with
10-20 real questions: expected source, wrong-scope leakage, retrieval latency and
answer evidence. Try plain index/file reads first, QMD lexical retrieval second,
and semantic/reranking only if recall justifies extra models/maintenance. Do not
build a vector database merely because the number of folders grows.

## Sources and limits

Targeted primary-source review, not an exhaustive crawl of every release. Hermes,
GitHub and skills.sh were examined. X fetches in the research task returned
**403 Forbidden**, so no recommendation relies on X posts. Native Windows support
and installation details must be checked for the selected version during any
pilot; nothing here was installed or benchmarked.

- [O1] OpenAI skills: `https://developers.openai.com/codex/skills/` (currently
  redirects to `https://learn.chatgpt.com/docs/build-skills`).
- [O2] OpenAI configuration reference: `https://developers.openai.com/codex/config-reference/`
  (currently redirects to `https://learn.chatgpt.com/docs/config-file/config-reference`).
- [C1] Claude MCP: `https://code.claude.com/docs/en/mcp`.
- [H1] Hermes memory: `https://hermes-agent.nousresearch.com/docs/user-guide/features/memory`.
- [H2] Hermes profiles: `https://hermes-agent.nousresearch.com/docs/user-guide/profiles`.
- [H3] Hermes plugins: `https://hermes-agent.nousresearch.com/docs/user-guide/features/plugins`.
- [H4] Hermes tool search: `https://hermes-agent.nousresearch.com/docs/user-guide/features/tool-search`.
- [S1] Agent Skills specification: `https://agentskills.io/specification`.
- [S2] Skills CLI and directory: `https://github.com/vercel-labs/skills`, `https://skills.sh/docs`.
- [Q1] QMD: `https://github.com/tobi/qmd`.
- [A1] Honcho: `https://github.com/plastic-labs/honcho`.
- [A2] Mem0: `https://github.com/mem0ai/mem0`.
- [A3] Letta: `https://github.com/letta-ai/letta`.

The local graph was a Verify-tier discovery aid, generation
`2026-10-23T06:00:59Z`. Relevant changed/untracked paths required direct-source
checks; `docs/` and `local/` are excluded from indexing. No graph-completeness
claim is made. The audit inventory, exact source and current official documents
take precedence over stale graph snippets.
