# hermes-agent — Roadmap

> Autonomously maintained by the roadmap sync (reliability-first). Items cite reproducible codebase signals; acceptance is proven by cited evidence.

**Vision**: A reliable, customer-friendly repository advanced by evidence-cited roadmap cycles owned by the autonomy loop

**Pillars**: reliability work outranks customer-experience work; every roadmap item cites reproducible codebase signals; acceptance is proven by cited evidence, never claimed

## Fleet context

- upstreams (this repo builds on): .github, agent
- graph: evidence-derived (imports/refs/deploy surfaces); advisory

## Open items

### Reassess test coverage using tracked source paths
- id: `rm-002` | track: reliability | priority: 100.0 | status: candidate
- signals: reliability.no_tests:.github/scripts/run-workspace-checks.mjs
- acceptance: Recompute the untested-module cohort from git-tracked source on a clean checkout, excluding ignored worktrees and generated outputs; verify each candidate genuinely lacks coverage before adding tests. Never count scratch copies as independent untested modules.
- evidence: clean tracked-source inventory, reproducible test mapping and targeted test output

### Restore main's required CI checks to green
- id: `rm-078` | track: reliability | priority: 100.0 | status: candidate
- acceptance: (1) exactly one ruff config authority survives (ruff.toml XOR pyproject [tool.ruff]) and lint.yml's comment names the real one; (2) ruff check . and scripts/check-windows-footguns.py --all report zero findings on a clean checkout of main; (3) python scripts/check passes on clean main; (4) code-health ratchet covers the delegation stack (tools/delegate_session_tool.py, agent/opencode_client.py, agent/pi_rpc_client.py) so autonomy checkpoints cannot land red; (5) a push run on the landing commit shows both blocking lint lanes and the aggregate gate green
- evidence: campaign-recorded in hermes-agent ROADMAP.md

### Adopt upstream v0.23.4
- id: `rm-088` | track: reliability | priority: 98.0 | status: candidate
- signals: upstream release v0.23.4 (2026-11-24) un-adopted; fork adoption ledger at v0.23.3 (origin/main, PR #587)
- acceptance: (1) v0.23.4 tag merged via release-tag lineage; (2) every collision has a documented resolution before merge — carry the rm-079 collision classes (sessions.auto_prune vs fork housekeeping, session_reset retirement, tool renames, plugin compat import layer, one-gateway-per-machine multiplex vs HX002 seams, pm-owned envs, Python 3.14 runtime) plus the v0.23.4-window families: credential-pool cooldown (upstream #160792, follow-up to #160733), plugin-card admission/idempotency, pm Windows long-form paths, skills index settings; (3) fork features rebased and green: turn-lease focused battery + delegation-stack tests; (4) full_tests differential under the sanctioned CI A/B shape (patch-identical mirror PRs, census union; the baseline census must not grow on the fork-delta leg)
- evidence: campaign-recorded in hermes-agent ROADMAP.md (research run e049c027, attempt aa021769d3824ef09d413f740625117f); release window: 1,122 non-merge commits, +96,873/-6,703, 229 PRs, 281 closed issues; post-v0.23.4 window commit mapping (fetched 2026-11-27, run a385104d): collision families already have upstream-side landings to compare at adoption — default-plugins preflight 3fb803571/2c5b8d4db/8537fa24b (#160799), pm venv-skip e4e693f95/aff976794/5ba14569d (#160796), Anthropic bench naming + aux model gate 32877ea71 (#160792), plugin-card ownership family 74f2cb9c6..961128188, pm Windows long-form paths c72a8a0d5..dfba8ce66

### Clear the two JS-lane blockers
- id: `rm-080` | track: reliability | priority: 95.0 | status: candidate
- acceptance: (1) the engines contract is re-pointed at pm's node provisioning (or install.sh regains gates for every engines arm) and tests-js/engines-satisfiable.test.ts passes from a clean checkout without network; (2) the JS & TS lane installs libx11-dev/libxi-dev (or otherwise compiles/skips the x11 monitor) and is green on a main push run
- evidence: campaign-recorded in hermes-agent ROADMAP.md

### Forward-port the macOS CLT git-stub guard family
- id: `rm-107` | track: reliability | priority: 93.0 | status: candidate
- signals: the fork resolves git via bare shutil.which("git") at hermes_cli/boot_bootstrap.py:80, hermes_cli/git_credentials.py:90, hermes_cli/plugins_cmd.py:66, hermes_cli/_early_recovery.py:313, hermes_cli/main_tui_launch.py:153, hermes_cli/update_pause_record.py:150, hermes_cli/mcp_catalog.py:445 and tools/checkpoint_manager_profile_rename.py:92, with zero macOS Command-Line-Tools stub awareness anywhere in hermes_platform/ (grep-verified 2026-11-28); upstream PR #159834 family (~19 commits, post-v0.23.4 so NOT carried by the rm-088 tag merge) adds a resolver that detects the uninstalled-CLT /usr/bin/git stub
- acceptance: (1) a fork hermes_platform git resolver (resolve_usable_git: bounded xcode-select -p probe, DEVELOPER_DIR honored, PATH entries resolved against the child cwd) exists and every bare which("git") site routes through it; (2) hermes_cli/web_git.py review_push/review_revert refuse with a CLT install hint on stub-only resolution and Desktop callers propagate no-git resolution instead of probing; (3) invariant tests red on base for the stub-detected and CLT-present cases, green after
- evidence: campaign-recorded in hermes-agent ROADMAP.md; research run 123f9b52 research attempt 8e55a1c92f4141fbb747f86c6b599189 (2026-11-28) — fork-site greps + upstream SHA map (63f2f535c03, 658c65ff19c, d8e6cfa2b38, 3f1e2414f0e, aa50c7d537d, 984f2959756, b09f6f5174b, 8d0db4c39f5, 1765267a26b, 5688461d66f, bcee30e5aba); fork seams hermes_platform/resolver/core.py and hermes_cli/web_git.py:345/:415/:557

### Prompt-cache lifecycle subsystem adoption (warmer / tier / edge)
- id: `rm-108` | track: reliability | priority: 92.0 | status: candidate
- signals: upstream post-v0.23.4 agent/prompt_cache_lifecycle/ package (warmer, tier, edge, in_flight, replay, economics — absent in the fork; fork agent/ has only prompt_caching.py, prompt_cache_boundary.py, prompt_cache_scope.py) fixes a 9-commit race family (#160322 keep a request's prompt warm while its reply generates; 5m-tier chats stay warm between messages and compact only at the edge; one-snapshot tier checks; a late keep-alive never rewinds a newer fold; keep-alives priced as input); the fork's #1 invariant is per-conversation prompt caching and rm-088's collision list does not name this subsystem
- acceptance: (1) adoption decision recorded with the upstream package mapped to fork seams — port, re-derive, or reject with reason; (2) if ported: keep-warm-while-replying and tier-continuity invariants proven red on base and green after, with cache-hit telemetry for one warmed conversation; (3) the late-keep-alive vs newer-fold interaction has a regression test
- evidence: campaign-recorded in hermes-agent ROADMAP.md; research run 123f9b52 research attempt 8e55a1c9 (2026-11-28) — upstream SHAs 112ec9176bd, e068806a924, 6be2ab575ac, f5a3454590c, ed1cbc8de49, 09599f09a0f, bf24d050e1a, 6a73bd93901, cd7b6099236; ls-tree verification on both sides

### Refactor verified tracked complexity hotspots
- id: `rm-001` | track: reliability | priority: 90.0 | status: candidate
- signals: reliability.complexity_hot:agent/auxiliary_client.py::L1
- acceptance: Recompute branch complexity from tracked source files only, exclude ignored web_dist bundles, then characterize and refactor a verified hotspot without changing behavior.
- evidence: clean tracked-source complexity report, characterization tests and focused validation

### Guard the roadmap render to tracked signals
- id: `rm-081` | track: reliability | priority: 90.0 | status: candidate
- acceptance: (1) an in-repo guard test parses ROADMAP.md and fails when any signals/acceptance-cited path is untracked or nonexistent (proven red on the pre-fix render, green after); (2) ROADMAP carries tracked-only signals from here on; renderer-side ignore-respecting scan filed to the autonomy stack
- evidence: campaign-recorded in hermes-agent ROADMAP.md

### Credential-pool coherence: single-use deferral set + upstream cooldown family
- id: `rm-089` | track: reliability | priority: 90.0 | status: candidate
- signals: agent/credential_pool.py:2096 selection-time deferral set (`_TOKENS_SINGLETON_PROVIDERS`) omits anthropic, which `_SINGLE_USE_REFRESH_PROVIDERS` (credential_pool.py:935) includes, so credential_pool.py:2099 refreshes under the in-process pool lock
- acceptance: (1) the select()/acquire_lease deferral predicate equals the single-use set (anthropic and plugin-hook rows deferred like codex/xai); (2) the cross-process auth-store lock is never held across a network POST while the in-process pool lock is held — invariant tests proven red on base and green after; (3) upstream #160792 behaviors ported or recorded as rm-088 adoption collisions (cooldown errors name their scope, carry the reset, gate aux) and #160778 write-time credential refusal triaged
- evidence: campaign-recorded in hermes-agent ROADMAP.md; validation-lineage finding CP-1 (assess attempt 75065662e8f14e9b877aabf2c6022478) with reproducible file/line cites; upstream landed #160792 on 2026-11-27 (commit 32877ea71) — port/compare at adoption; the reactive forced-refresh hold discovered by run a385104d assess attempt 3be13582 is filed as rm-104; acceptance clauses 1-2 implemented in-tree this run (deferral predicate + deferred sweep + lock-probe invariants) and validated by implement attempt 98f0b70d (battery 10 files / 102 tests green, pinned ruff clean) — closure pending ship-phase commit; clause 3 remains adoption-time work; run 123f9b52 assess attempt 18eec9f68ff241468bce52e9a1679800 (2026-11-28) independently verified the lock-release design (flock + waiter re-sync — no double-POST path; battery 8 files / 83 tests green) but found the uncommitted delta grows agent/credential_pool.py to 3123 lines vs 3097 on main (FILE_LINES ratchet: over-cap units may only go down; scripts/check --only health red) — the ship-phase commit MUST offset at least 26 lines into a topical sibling; clause 3 compare-set extended by research attempt 8e55a1c9 (2026-11-28): plan-window rotation family 46627faadf9/338b32484f4/5c34d426401/2c8c70f370c (account-wide Claude plan windows bench the credential until reset; first-429 rotation; spent windows hold env tokens)

### Forward-port gateway host-lock identity if adoption slips
- id: `rm-082` | track: reliability | priority: 88.0 | status: candidate
- acceptance: (1) liveness never infers identity from argv substrings; host-lock/boot-epoch decide; (2) invariant tests are red on base for the recycled-PID and post-reboot-refusal cases and green after; (3) gateway/AGENTS.md HX003 guidance is updated to the new doctrine
- evidence: campaign-recorded in hermes-agent ROADMAP.md

### Session-search correctness family forward-port
- id: `rm-109` | track: reliability | priority: 86.0 | status: candidate
- signals: tools/session_search_tool.py (818 lines) shares upstream's lineage/live-context skip logic (:215, :400-409, :533) with hermes_state_search.py / hermes_state_fts.py backing; upstream's 10-commit post-tag family fixes discover returning 0 results or its own search echoes (#156687), tool output lost to re-compaction, mixed-role date ordering, result capping, and query ignored when session_id is set; no rm-* item covers session search
- acceptance: (1) the five behavior fixes port onto the fork's tool with characterization tests red on base for each (empty discover, echo-self, post-compaction output loss, date ordering, session_id+query); (2) the live-context exclusion keeps excluding the asking session's own prompts while no longer dropping real history; (3) the search battery runs green via scripts/run_tests.sh
- evidence: campaign-recorded in hermes-agent ROADMAP.md; research run 123f9b52 research attempt 8e55a1c9 (2026-11-28) — upstream SHAs 40787a60e17 (#156687), 58d90c6df1e, 0389da0f73c, c1fe82b197d, 7d37db95e5a, 45e9584556a, 14eb3f3489c, 0860ff9b0cc, c075cb45b41, ead1708aecd

### Add real coverage for genuinely untested tracked modules
- id: `rm-083` | track: reliability | priority: 85.0 | status: candidate
- acceptance: a fresh tracked-tree scan produces the cohort of modules with no corresponding test file (listed in the PR); every cohort module gains a test file with at least one passing test run via scripts/run_tests.sh; suite delta green
- evidence: campaign-recorded in hermes-agent ROADMAP.md

### Fresh-window adoption gate: serial profile cold start + leaked cron sessions
- id: `rm-097` | track: reliability | priority: 84.0 | status: candidate
- signals: upstream issues #160841 (P2, 2026-11-27: gateway cold start pays one full idle Telegram long-poll window per profile, serially — 45.8s boot with 4 bots) and #160855 (P2, 2026-11-27: leaked open cron sessions can't be pruned and saturate the gateway loop into a liveness-watchdog restart loop; unclean stop leaves stale ownership blocking dashboard writes); fork seams gateway/run.py multiplex (:1198, :1576-1594) and tui_gateway/session_reaper.py + cron/
- acceptance: (1) on the rm-088 successor adoption tree, both bugs have regression tests in the fork's suite — a 4-profile fixture observes non-serial boot warm-up, and a leaked/crashed cron session is pruned by the reaper sweep instead of saturating the loop; (2) if upstream has not fixed either by adoption time, the fork lands its own patch with those tests red on base; (3) boot-timing evidence for a 4-profile cold start recorded before/after
- evidence: campaign-recorded repro + red/green runs; upstream issue refs #160841, #160855; gateway/run.py + session_reaper line cites

### Prompt-cache-safe /reload-plugins surface
- id: `rm-110` | track: reliability | priority: 83.0 | status: candidate
- signals: upstream #54941 (hot-reload plugins.enabled without starting a new session) and #160964 (host gateway reload pass seeds marker-less dirs under profiles/, misclassified by marker-based discovery); the fork already owns the cache-safe pieces — gateway/control_socket.py:546-554 reload_gateway_plugins ("Tools and prompt sections still apply next session; only handlers go live"), hermes_cli/plugins_activation_live.py per-plugin live activation, gateway/slash_commands.py:1079/:1113 /reload-mcp + /reload-skills — but no /reload-plugins slash/CLI surface and no reload-dir hygiene tests
- acceptance: (1) /reload-plugins slash + CLI command triggers re-discovery and live adapter re-wire through the existing control verb, with the model-facing tool array byte-identical across the reload (cache-safety invariant test); (2) the reload pass leaves no marker-less dirs under profile homes — hygiene test red on the seeded-dir repro, green after; (3) a conversation spanning the reload keeps its cached prefix (prefix-digest assertion or hit telemetry)
- evidence: campaign-recorded in hermes-agent ROADMAP.md; research run 123f9b52 research attempt 8e55a1c9 (2026-11-28); upstream issue refs #54941, #160964; fork seam cites as above

### Background idle compaction on every route
- id: `rm-111` | track: reliability | priority: 81.0 | status: candidate
- signals: agent/turn_context_compaction.py:144-181 _idle_compaction fires only at turn start, so the user's first message after a long idle waits for the summary; upstream 170d9637eab (+ad7e88f0ab3, 7c57dbf4057, 5b1e7de42c4, bc89a99ffeb) claims idle chats on the housekeeping tick for every route with semaphore + profile scope + claim gate, gaps measured from the transcript (#79357) — local/unpriced routes currently never compact
- acceptance: (1) idle chats past idle_compact_after_seconds compact in the background regardless of route; (2) the claim gate + profile scope prevent double-compaction under multiplex; (3) repro test red on base (idle local-route chat never compacts), green after; first-message-after-idle latency evidence recorded before/after
- evidence: campaign-recorded in hermes-agent ROADMAP.md; research run 123f9b52 research attempt 8e55a1c9 (2026-11-28); upstream SHAs as cited; fork seams agent/turn_context_compaction.py + gateway/run_watchers.py

### Decompose tracked complexity hots
- id: `rm-084` | track: reliability | priority: 80.0 | status: candidate
- acceptance: flagged functions decompose below the branch threshold with characterization tests locking behavior; auxiliary_client.py shrinks or carries an explicit per-unit offset plan under the code-health ratchet rules
- evidence: campaign-recorded in hermes-agent ROADMAP.md

### Guardian-approval audit trail + de-escalation calibration
- id: `rm-090` | track: reliability | priority: 80.0 | status: candidate
- signals: upstream issue #160801 (P2): smart approvals escalate harmless commands and nothing records what the guardian answered
- acceptance: (1) every approval decision is persisted (command, verdict, actor, reason) in a queryable log; (2) a calibration test set for harmless-command false escalations is added, with the guardian's recorded answers asserted in tests; (3) scoped as ordinary public hardening (SECURITY.md 3.2), no 3.1 finding involved
- evidence: campaign-recorded in hermes-agent ROADMAP.md; upstream issue ref #160801; ecosystem precedent: opencode v2.4.2 site-scoped "always allow" for web fetch (#66000, 2026-11-26)

### Kanban: legitimate terminal states booked as failures
- id: `rm-112` | track: reliability | priority: 79.0 | status: candidate
- signals: upstream #160963 (headless worker stopped by a consent refusal exits nonzero, is booked as a crash, and the respawn breaker auto-blocks) — hermes_cli/kanban_db_dispatch.py:261-269 _exit_code_kind maps only clean/rate_limited/terminal_provider, so a consent-refusal exit lands in nonzero_exit → crash accounting (:1338-1350); upstream #146237 (desktop card reassign across profiles fails 403) — hermes_cli/dashboard_auth/native_http.py:42-89 profile-scope guard, while hermes_cli/kanban_transfer.py already owns the safe cross-profile scrub + relocalize pattern
- acceptance: (1) a consent-refusal exit kind exists (exit-code contract with the worker client) and is excluded from crash accounting and the breaker — test red on base (stopped ≠ crashed); (2) cross-profile single-card reassign goes through a sanctioned transfer (scope guard + scrub/relocalize reuse) instead of a blanket 403, with an authorization test; (3) failure-accounting battery green via scripts/run_tests.sh
- evidence: campaign-recorded in hermes-agent ROADMAP.md; research run 123f9b52 research attempt 8e55a1c9 (2026-11-28); upstream issue refs #160963, #146237; fork seam cites as above

### Docker boot: per-profile fault isolation
- id: `rm-113` | track: reliability | priority: 77.0 | status: candidate
- signals: upstream #160941 (boot reconciliation crashes when one profile's gateway_state.json holds valid JSON in a shape the reconciler doesn't expect, bricking boot for all profiles); fork seams hermes_cli/container_boot.py (profile walk + auto-start, exec'd by docker/cont-init.d/02-reconcile-profiles) and hermes_cli/gateway_runtime_multiplex.py:59 read_runtime_status
- acceptance: (1) one profile's bad-but-valid state file is skipped with a warning while the remaining profiles boot (repro test: one poisoned file among healthy ones); (2) the poisoned profile surfaces a readable recovery path in the logs, not a crash; (3) container-boot battery green
- evidence: campaign-recorded in hermes-agent ROADMAP.md; research run 123f9b52 research attempt 8e55a1c9 (2026-11-28); upstream issue ref #160941; fork seam cites as above

### Delegation mid-turn result delivery + completed-delegation lookup
- id: `rm-114` | track: reliability | priority: 76.0 | status: candidate
- signals: upstream #136703 (delegations finishing while the parent is mid-turn wait for a new turn; delegation.busy_result_mode proposal) and #158430 (completed-delegation linkage lookup + after-the-fact approval workflow); the fork's invested surface: tools/delegate_session_tool.py:1390 busy-session gating, :1511 mid-turn abort/reopen, agent/delegate_salvage.py salvage banking, and the turn-loop phases as proven insertion points
- acceptance: (1) a delegation completing while the parent is mid-turn delivers its result within the same turn (or at an explicit drain point) without waiting for a new user message — invariant test red on base; (2) a lookup surface (CLI or tool) resolves a completed delegation's result/artifact by id with the approval workflow available after the fact; (3) delegation + turn-loop batteries green via scripts/run_tests.sh
- evidence: campaign-recorded in hermes-agent ROADMAP.md; research run 123f9b52 research attempt 8e55a1c9 (2026-11-28); upstream issue refs #136703, #158430; fork seam cites as above

### ACP adapter currency: schema v1.35 contract tests + v2.0 watch
- id: `rm-091` | track: reliability | priority: 75.0 | status: candidate
- signals: ACP adapter surfaces (hermes_cli/subcommands/acp.py, gateway/session_acp_lifecycle.py) vs ACP schema releases v1.35.0 and v2.0.0-beta.4 (2026-11-23, zed-industries/agent-client-protocol)
- acceptance: (1) the adapter pins the schema revision it implements and gains contract tests against it; (2) rm-086's acp_adapter ImportErrors stay eliminated from the full-suite census; (3) a v2.0-beta breakage note is recorded in-tree before the spec ships stable, with upstream #154051 (ACP ingress rewrite hook) and #160797 (OSC 7577 program resume) assessed for fork-fit
- evidence: campaign-recorded in hermes-agent ROADMAP.md; ACP release refs schema-v1.35.0, schema-v2.0.0-beta.4; assess upstream #160818 (provider-profile streaming opt-in) for the fork-fit note at contract-test time; repo moved zed-industries → agentclientprotocol org (checked 2026-11-28, run 123f9b52 research attempt 8e55a1c9: tags unchanged — v1.22.0/schema-v1.35.0 2026-11-23T21:40Z, schema-v2.0.0-beta.4 22:10Z) — audit adapter/docs/watch automation for rotting zed-industries URLs

### Bundled-skills conformance battery
- id: `rm-098` | track: reliability | priority: 72.0 | status: candidate
- signals: upstream filed 13 bundled-skill defect issues in one day (2026-11-27, #160820–#160834 wave) including security anti-patterns — #160821 (password in argv), #160824 (serve.sh binds all interfaces), #160813 (hook examples read env vars never set), #160826 (blind branch deletes); fork ships skills/ (14 bundles) + optional-skills/ (23) under skills/AGENTS.md with the curator (agent/curator*.py) and no automated conformance gate
- acceptance: (1) a skills QA lane (scripts/check extension or scheduled job) lints frontmatter + referenced paths and flags the anti-pattern classes (secrets in argv, 0.0.0.0 binds, literal `~/` writes, unpinned destructive git operations); (2) it dry-runs each bundled skill's worked example in a sandboxed HERMES_HOME; (3) proven red on at least 3 of the filed defect classes reproduced on the fork's own bundles, green after fixes
- evidence: campaign-recorded red/green battery runs + the defect-class census; upstream refs as cited

### Move fork updates to upstream release channels
- id: `rm-085` | track: reliability | priority: 70.0 | status: candidate
- acceptance: fork update docs describe channel selection and rollback; an update dry-run follows the release tag without a stitch commit
- evidence: campaign-recorded in hermes-agent ROADMAP.md

### MCP spec 2026-07-28 alignment audit
- id: `rm-092` | track: reliability | priority: 70.0 | status: candidate
- signals: MCP spec revisions 2025-11-25 to 2026-07-28 vs tools/mcp_tool.py and the plugin catalog
- acceptance: (1) a per-spec-change conformance note (elicitation, streamable HTTP transport, authorization) is recorded in-tree; (2) every gap is filed as a roadmap item or closed as not-applicable with a reason; (3) affected MCP tests run green via scripts/run_tests.sh
- evidence: campaign-recorded in hermes-agent ROADMAP.md; modelcontextprotocol release 2026-07-28; MCP governance landed SEP-3398 (PR #3550, 2026-11-26): six-month releases, named release managers, next spec target 2027-03-30 (replaces December 2026) — plan this audit's cadence against it (checked 2026-11-28, run 123f9b52 research attempt 8e55a1c9)

### Dependency refresh window 2026-11
- id: `rm-099` | track: reliability | priority: 68.0 | status: candidate
- signals: PyPI drift vs pyproject.toml exact pins (checked 2026-11-27, run a385104d): openai 2.24.0→3.60.0 (major, 2026-11-26), httpx 0.28.1→0.29.0 (2026-11-26), rich 14.3.3→15.0.0, certifi 2026.10.19→2026.11.20, requests 2.33.0→2.34.2, tenacity 9.1.4→9.2.1, truststore 0.10.4→0.10.5, python-dotenv 1.2.2→1.2.4, ruamel.yaml 0.18.16→0.19.1; rechecked 2026-11-28 (run 123f9b52 research attempt 8e55a1c9): those nine show no further drift — NEW beyond the list: pydantic 2.13.4→2.14.4 (pulls pydantic-core 2.46.4→2.50.5, the fork's one segfault-history component, pyproject.toml:71-75; 2.14.0 carries GHSA-gj4f-r7mf-jjxh + GHSA-955g-x97g-8mcp), anthropic 0.87.0→2.14.0 (two-major drift on a CVE-motivated pin, pyproject.toml:236; test fakes import private SDK paths), croniter 6.0.0→7.0.0 (2026-11-09; stewardship moved to the pallets-eco org), minors Markdown 3.10.2→3.11.4 (default message-delivery HTML path), firecrawl-anydoc 0.2.4→0.2.5, packaging 26.0→26.4, prompt_toolkit 3.0.52→3.0.53, cryptography 50.0.1→50.0.2; urllib3 is the last range-shaped core pin (pyproject.toml:105) with an expired freshness rationale (2.8.0 since 2026-09-15)
- acceptance: (1) per-pin collision note first — openai 3.x API surface vs every openai-compat call site, httpx 0.29 transport, rich 15 console API, ruamel 0.19.x re-verifies the Windows-ARM64 clib wheel constraint that pinned 0.18.16; (2) bumps land in dependency order with `hermes pm lock` + uv.lock committed; (3) certifi + requests first (security-adjacent); full_tests green on the landing commit; (4) pydantic carries a segfault regression note for the OpenAI-SDK off-main-thread path before any bump, and anthropic 2.x carries a private-path test-fake migration plan; (5) urllib3 converges to an exact pin — the range's freshness rationale expired
- evidence: campaign-recorded collision notes + bump PRs with lockfile; PyPI versions as of 2026-11-27; recheck provenance run 123f9b52 research attempt 8e55a1c9 (PyPI JSON API 2026-11-28, pins sed-verified in pyproject.toml)

### General profile backup: hermes backup create/list/restore
- id: `rm-100` | track: reliability | priority: 66.0 | status: candidate
- signals: upstream #12238 (43 reactions: automatic backup & version control for ~/.hermes/) and #20510 (24: cloud sync adjacency) — zero fork coverage; the snapshot machinery already exists welded to the update path (hermes_cli/update_cmd.py:115-116 _run_pre_update_backup/_restore_state_db_from_snapshot, :235-246 updates.pre_update_backup)
- acceptance: (1) `hermes backup create|list|restore` covers per-profile SessionDB, config.yaml, skills tree, memory store, and plugin state with an atomic digest manifest; (2) retention window configurable; (3) restore proven by an E2E test against a temp HERMES_HOME; (4) the update path refactored onto the same snapshot core without behavior change
- evidence: campaign-recorded E2E restore run + manifest format note; update_cmd.py line cites

### Terminal-protocol adoption: OSC 7577 port + watchlist
- id: `rm-115` | track: customer-experience | priority: 62.0 | status: candidate
- signals: upstream landed OSC 7577 program-resume (2053d341e2e ~1.2k insertions: hermes_cli/program_resume.py + ui-tui/src/lib/programResume.ts, gated by display.program_resume) with TUI/CLI/gateway follow-ups (0bb0a5b8bb8, 943bcb22bbf, 30bff5e45c3) — all post-v0.23.4, not carried by the rm-088 tag merge; the fork's OSC inventory today is 9/777 (hermes_cli/terminal_notify.py:44-71), 52 (hermes_cli/clipboard.py:109), 11 (tui_gateway/methods_config_set.py:368); watchlist: OSC 133 semantic prompt/output zones (natural compression-boundary feed), OSC 9;4 progress, DECSET 2026 synchronized output
- acceptance: (1) OSC 7577 resume lands on all three surfaces (classic CLI, Ink TUI, gateway chat) behind display.program_resume, opt-in and default-off, with a pane-environment token test; (2) a per-sequence adoption note records the adopt/reject-with-reason decision for OSC 133, OSC 9;4 and DECSET 2026; (3) TUI + CLI tests green via scripts/run_tests.sh
- evidence: campaign-recorded in hermes-agent ROADMAP.md; research run 123f9b52 research attempt 8e55a1c9 (2026-11-28); upstream SHAs as cited; fork OSC inventory cites as above

### Post-adoption capability shortlist
- id: `rm-086` | track: reliability | priority: 60.0 | status: candidate
- acceptance: acp_adapter ImportErrors eliminated from the full-suite census; each capability decision recorded with its upstream issue ref and a fork-fit note
- evidence: campaign-recorded in hermes-agent ROADMAP.md

### Agent Skills open-standard interop for skills_hub
- id: `rm-101` | track: customer-experience | priority: 58.0 | status: candidate
- signals: agentskills/agentskills spec (27,695 stars, pushed 2026-11-04) is the ecosystem SKILL.md convergence point; the fork skills_hub snapshot format is fork-private (hermes_cli/skills_hub.py) while fork SKILL.md frontmatter (skills/research/arxiv/SKILL.md) is already a spec superset
- acceptance: (1) snapshot export emits spec-conformant skill trees (one SKILL.md per skill); (2) import accepts spec-format bundles/zips/repos through the existing quarantine + scan gate; (3) a conformance test pins the spec fields in both directions; (4) a plugin-catalog note records the interop decision
- evidence: campaign-recorded conformance test + round-trip (export → external import, external → import) runs; spec repo ref agentskills/agentskills; spec governance: donated to LF Projects via AAIF (PRs #648/#649, 2026-11-04) — vendor-neutral stewardship is a stability signal for the interop investment (checked 2026-11-28, run 123f9b52 research attempt 8e55a1c9)

### Cron sessions must bind memory-provider tools
- id: `rm-116` | track: reliability | priority: 57.0 | status: candidate
- signals: upstream #160945 (cron agent sessions never get the external memory provider's tools, so scheduled jobs lose recall/store despite the provider being configured); the fork carries the exact precedent as an in-tree comment — cron/scheduler.py:1855: cron jobs "never saw any MCP tools" until servers were registered before AIAgent construction (#4219); wiring points: agent/memory_manager_tools.py, cron/job_definition.py:16 enabled_toolsets
- acceptance: (1) a cron job with a configured external memory provider receives its tools in-session — repro test red on base; (2) the binding follows the MCP precedent (register before AIAgent construction, idempotent, non-fatal on provider failure); (3) cron battery green via scripts/run_tests.sh
- evidence: campaign-recorded in hermes-agent ROADMAP.md; research run 123f9b52 research attempt 8e55a1c9 (2026-11-28); upstream issue ref #160945; fork precedent cite cron/scheduler.py:1855

### Skills-hub non-interactive prompt consistency
- id: `rm-093` | track: reliability | priority: 55.0 | status: candidate
- signals: hermes_cli/skills_hub.py:1509 calls do_install without skip_confirm, violating the module's own slash-surface rule at skills_hub.py:1636-1638 (input() hangs in prompt_toolkit; EOF declines on non-TTY surfaces)
- acceptance: (1) one sweep audits every do_* reachable from slash/gateway surfaces for blocking input() prompts, with the audit list in the PR; (2) snapshot import honors skip_confirm on non-interactive surfaces, with a regression test proving the prompt is skipped; (3) targeted skills tests green via scripts/run_tests.sh
- evidence: campaign-recorded in hermes-agent ROADMAP.md; fresh finding NEW-1 from validation run e049c027 assess attempt 75065662e8f14e9b877aabf2c6022478; remediation implemented in-tree this run (snapshot-import skip_confirm + non-interactive prompt regression tests) and validated green by implement attempt 98f0b70d (tests/hermes_cli/test_skills_hub.py in the 10-file battery) — closure pending ship-phase commit

### Credential-pool per-conversation account affinity seam
- id: `rm-102` | track: reliability | priority: 52.0 | status: candidate
- signals: upstream #160828 (P2, 2026-11-27, revives #133126): per-conversation account affinity for Anthropic OAuth pools; fork seam agent/credential_pool.py:2115-2168 (_select_unlocked strategy machinery: STRATEGY_LEAST_USED/ROUND_ROBIN/random, request_count)
- acceptance: (1) an opt-in per-conversation pin (conversation → entry id with TTL) is honored across select()/acquire_lease; (2) the pin is released on bench, exhaustion, or DEAD with a test per release path; (3) profile-scoped (HX002) and off by default; (4) invariant tests red on base (rotation ignores conversation identity) and green after
- evidence: campaign-recorded invariant tests + config surface; upstream issue ref #160828

### Validation-gated skill self-improvement ("skill-sleep")
- id: `rm-117` | track: customer-experience | priority: 51.0 | status: candidate
- signals: upstream #71266 (native skill-sleep: validation-gated, staged self-modification) and #136931 (self-improvement regresses good workflows when transient lessons bake in); the fork's curator already implements the safe skeleton — agent/curator.py lifecycle auto-transitions with pinned bypass and opt-in consolidation (DEFAULT_CONSOLIDATE=False, never-delete), agent/curator_backup.py backups
- acceptance: (1) a sleep/staged lifecycle state holds a skill's self-proposed edits until observed outcomes validate them, with promotion/discard recorded; (2) a durable-vs-transient gate decides what bakes in — a transient-lesson repro test proves a bad lesson is not promoted; (3) pinned skills bypass entirely; (4) curator battery plus a red-on-base promotion test green via scripts/run_tests.sh
- evidence: campaign-recorded in hermes-agent ROADMAP.md; research run 123f9b52 research attempt 8e55a1c9 (2026-11-28); upstream issue refs #71266, #136931; fork curator skeleton cites as above

### Agent-core deep-read burn-down
- id: `rm-094` | track: reliability | priority: 50.0 | status: candidate
- signals: agent/chat_completion_helpers.py, agent/agent_runtime_helpers.py, agent/context_compressor.py — the largest tracked agent-core modules never fully audited across 28+ validation passes
- acceptance: (1) each of the three modules receives a full-read audit with findings filed or a clean-read note recorded; (2) characterization tests added for the two riskiest verified behaviors; (3) code-health ratchet coverage extended or an explicit per-unit offset plan recorded (complements rm-078 clause 4)
- evidence: campaign-recorded in hermes-agent ROADMAP.md; validation-lineage hand-off backlog

### Gateway platform permission tiers (owner/admin/user/guest)
- id: `rm-103` | track: reliability | priority: 48.0 | status: candidate
- signals: upstream #527 (26 reactions: RBAC for messenger platforms) — zero fork coverage; ecosystem direction validated by opencode v2.4.2's site-scoped "always allow" (#66000, 2026-11-26)
- acceptance: (1) a per-platform role model (owner/admin/user/guest) wired into the existing message-guard seam, deny-by-default for admin/destructive actions from non-owners; (2) scoped to one platform family first (Telegram) with per-family tests; (3) config via the existing platform config blocks; (4) the guard audit list recorded in the PR
- evidence: campaign-recorded per-family tests + guard audit; upstream issue ref #527

### Group-chat transcript render perf
- id: `rm-095` | track: customer-experience | priority: 45.0 | status: candidate
- signals: upstream issue #159194 (P2): group chat lags while typing — transcript re-renders every message on each keystroke
- acceptance: (1) the keystroke path stops re-rendering settled transcript lines (memoization or incremental render); (2) before/after frame timings for a 100-message group chat recorded in the PR; (3) affected webapp/TUI tests green
- evidence: campaign-recorded in hermes-agent ROADMAP.md; upstream issue ref #159194

### Reactive forced-refresh pool-lock hold (extends rm-089)
- id: `rm-104` | track: reliability | priority: 44.0 | status: candidate
- signals: agent/credential_pool.py:2375-2377 try_refresh_current and :2379-2401 try_refresh_matching run _refresh_entry(force=True) (the single-use flock branch, :1493-1516) INSIDE `with self._lock`, reachable from live 401 traffic (agent/auxiliary_client.py:3854 anthropic recovery, :3745 provider-generic recovery, hermes_cli/proxy/adapters/xai.py:75, tools/xai_http.py:209); discovered by run a385104d assess attempt 3be13582 (NEW-1, P4)
- acceptance: (1) try_refresh_current/try_refresh_matching release the pool lock across _refresh_entry (merge via the self-locking mutation primitives, re-acquire to return) or defer flock-set rows the way select() does; (2) cross-thread lock-probe invariant tests for both methods, red on base and green after; (3) the _available_entries docstring (:2017-2023) updated to name the single-use set + plugin-hook rows (assess NEW-2 rider)
- evidence: campaign-recorded red/green invariant runs; file/line cites as above; implemented by run a385104d implement attempt 98f0b70d — probes red on base (2 failures with the exact lock-hold assertions), green after release-and-reacquire (5/5), battery 10 files / 102 tests green, pinned ruff 0.17.1 clean, NEW-2 docstring rider included — closure pending ship-phase commit

### Two low-severity cleanups
- id: `rm-087` | track: reliability | priority: 40.0 | status: candidate
- acceptance: the fallback names an uploadable artifact (or the handoff JSON provably exists at the tag path); the next AGENTS.md addition routes to an area file and the hub stays under cap
- evidence: campaign-recorded in hermes-agent ROADMAP.md

### Managed-browser cookie durability + install/upgrade UX family
- id: `rm-096` | track: customer-experience | priority: 40.0 | status: candidate
- signals: upstream issues #160804 (P2), #148532 (P2), #160799 (P3), #160796 (P3)
- acceptance: (1) stopping managed Chromium immediately after sign-in preserves the fresh persistent cookie — regression test; (2) a docker image upgrade no longer rebuilds extras into the data volume — volume contents compared before/after upgrade in a test; (3) default-catalog-plugin bootstrap before first gateway start (#160799) and venv-rebuild skip for core-satisfied plugins (#160796) each land with a test or a recorded fork-fit collision note
- evidence: campaign-recorded in hermes-agent ROADMAP.md; upstream issue refs as cited; upstream landing refs for clause 3 (fetched 2026-11-27): #160799 → default-plugins preflight 3fb803571/2c5b8d4db/8537fa24b, #160796 → venv-rebuild skip e4e693f95/aff976794/5ba14569d

### Mistral provider preset (plugin-first)
- id: `rm-105` | track: customer-experience | priority: 36.0 | status: candidate
- signals: upstream #20859 (41 reactions); no first-class Mistral support — plugins/model-providers/custom/__init__.py:13-16 names Mistral only as a strict-temperature host example; reachable today only via the custom OpenAI-compat plugin with manual config
- acceptance: (1) a model-provider plugin preset (base URL, auth flow, model list, think/temperature guard awareness) registered through the existing plugin surface; (2) preset install + first inference proven by test; (3) an adoption-collision note is recorded if upstream lands Mistral first
- evidence: campaign-recorded preset test run; upstream issue ref #20859

### User-configurable temperature behind the model-capability guards
- id: `rm-106` | track: customer-experience | priority: 34.0 | status: candidate
- signals: upstream #17565 (23 reactions); the fork's temperature machinery is model-capability-managed only (agent/auxiliary_client.py:584-645 fixed/model-managed classes; agent/anthropic_adapter.py:211+/:640/:705) with no user-facing setting (cli-config.yaml.example + config schema greps zero, checked 2026-11-27)
- acceptance: (1) an optional config temperature that each adapter guard clamps/ignores per model class — tests per guard class (Kimi/Moonshot server-side, OpenAI default-only, Anthropic thinking-mode); (2) default behavior unchanged when unset
- evidence: campaign-recorded guard-class tests; upstream issue ref #17565

## Closed items

- `rm-006` Port skills.auto_load from upstream — superseded
- `rm-007` Parameterize the native vision embed budget — superseded
- `rm-008` Refresh video generation model families — superseded
- `rm-009` Auto-install catalog-listed memory providers named in config — superseded
- `rm-010` Add the Blender MCP bridge and backend-local app discovery — superseded
- `rm-011` Decide gateway.multiplex_profiles default (upstream flipped to on) — superseded
- `rm-012` Port the upstream compression/loop hardening family — superseded
- `rm-013` Upgrade provider/protocol SDKs behind provider lanes — superseded
- `rm-014` Refresh CI supply-chain tooling (uv pylock, osv-scanner 2.6.0) — superseded
- `rm-015` Test the genuinely untested agent/ modules (supersedes rm-002's phantom list) — superseded
- `rm-016` Harden the roadmap sync against dirty scan environments — superseded
- `rm-017` Remove the dead _read_env_var and its dead-behavior test — superseded
- `rm-018` Make Windows venv holder detection token-exact — superseded
- `rm-019` Teach SHA pinning in the plugin-validate action snippet — superseded
- `rm-020` Port the upstream SSRF-guard routing for remote-party URL fetches — superseded
- `rm-021` Port the upstream security-fix family (lifecycle guard, api_server sanitize, keychain, oauth) — superseded
- `rm-023` Guard ROADMAP.md against sync-channel truncation (extends rm-016) — superseded
- `rm-024` Remove the dead as_exclusive_end parameter from _parse_iso_bound — superseded
- `rm-025` Document deliver:api_server in the cron user docs — superseded
- `rm-027` Triage the pristine-baseline full-suite failure and flake ledger — superseded
- `rm-079` Adopt upstream v0.22.2 (never v0.22.1) — superseded (fork adopted v0.23.3 via PR #587; successor rm-088 targets v0.23.4)

<!-- managed by hermes-roadmap render; do not edit by hand -->
