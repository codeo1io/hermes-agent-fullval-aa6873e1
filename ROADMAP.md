# hermes-agent — Roadmap

> Autonomously maintained by the roadmap sync (reliability-first). Items cite reproducible codebase signals; acceptance is proven by cited evidence.

**Vision**: A reliable, customer-friendly repository advanced by evidence-cited roadmap cycles owned by the autonomy loop

**Pillars**: reliability work outranks customer-experience work; every roadmap item cites reproducible codebase signals; acceptance is proven by cited evidence, never claimed

## Fleet context

- upstreams (this repo builds on): .github, agent
- graph: evidence-derived (imports/refs/deploy surfaces); advisory

## Open items

### Add test coverage for 20 untested module(s)
- id: `rm-002` | track: reliability | priority: 100.0 | status: candidate
- signals: reliability.no_tests:acp_adapter/__main__.py, reliability.no_tests:acp_adapter/elicitation.py, reliability.no_tests:acp_adapter/gateway_reply.py, reliability.no_tests:agent/agent_init_fallback.py, reliability.no_tests:agent/agent_init_ollama.py (+15 more)
- acceptance: Every module in ['acp_adapter/__main__.py', 'acp_adapter/elicitation.py', 'acp_adapter/gateway_reply.py', 'agent/agent_init_fallback.py', 'agent/agent_init_ollama.py', 'agent/agent_init_params.py', 'agent/api_request_hooks.py', 'agent/auxiliary_async_rebuild.py', 'agent/auxiliary_call_outcome.py', 'agent/auxiliary_codex_response.py', 'agent/auxiliary_custom_credentials.py', 'agent/auxiliary_fallback_recovery.py', 'agent/auxiliary_health.py', 'agent/auxiliary_local_runtime.py', 'agent/auxiliary_openai_url.py', 'agent/auxiliary_plugin_oauth.py', 'agent/auxiliary_profile_gates.py', 'agent/auxiliary_rate_limit_backoff.py', 'agent/bedrock_service_tiers.py', 'agent/cache_bounds.py'] has a corresponding test file with at least one passing test
- evidence: full suite green (python -m pytest -q) at HEAD; conductor validation digest validation:v1:<sha> recorded in the shipping PR

### Restore main's required CI checks to green
- id: `rm-078` | track: reliability | priority: 100.0 | status: candidate
- acceptance: (1) exactly one ruff config authority survives (ruff.toml XOR pyproject [tool.ruff]) and lint.yml's comment names the real one; (2) ruff check . and scripts/check-windows-footguns.py --all report zero findings on a clean checkout of main; (3) python scripts/check passes on clean main; (4) code-health ratchet covers the delegation stack (tools/delegate_session_tool.py, agent/opencode_client.py, agent/pi_rpc_client.py) so autonomy checkpoints cannot land red; (5) a push run on the landing commit shows both blocking lint lanes and the aggregate gate green
- evidence: campaign-recorded in hermes-agent ROADMAP.md

### Adopt the upstream v0.23 stable line (currently v0.23.5; never v0.22.1)
- id: `rm-079` | track: reliability | priority: 98.0 | status: candidate
- acceptance: (1) the target is the newest upstream stable tag at plan time (currently v0.23.5; a standing rule, not a frozen tag; never v0.22.1); (2) every collision has a documented resolution before merge: sessions.auto_prune default-on (90-day startup deletion) vs fork housekeeping/vacuum gates; session_reset idle/daily retirement; tool renames (todo->todo_list, cronjob->cronjob_manage, process->process_manage); plugin compat import layer removal; one-gateway-per-machine multiplex vs HX002 profile-binding seams; pm-owned envs; Python 3.14 runtime (KittenTTS unavailable); Hearth-window collisions: browser_* tools removed in favor of browser_exec, Electron 44 (macOS 13+, 64-bit Windows), `hermes mcp serve` moved to the mcp-serve plugin, Copilot moved to the github-copilot labs plugin, Word/PowerPoint/Excel skills merged into microsoft-office, gateway clients announcing which surface sent the turn; (3) the gateway idle-compaction dead path (upstream #79357: idle_compact_after_seconds never fires in gateway mode — the watchdog resets _last_activity_ts before the idle check reads it) is checked on the adopted tag, and PASSES there — the v0.23.5 window fixes it upstream ("idle gateway chats compact in the background on every route"); (4) fork features rebased and green: turn-lease focused battery + delegation-stack tests; (5) full_tests differential under the sanctioned CI A/B shape (patch-identical mirror PRs, census union; the v0.21.7 baseline of ~534 CI failures must not grow on the fork-delta leg)
- evidence: upstream releases API 2026-11-26 (run 9e3c research, attempt 283aa242): the old v0.22.2 target had aged 8 stable releases behind — v0.22.3-v0.22.7, v0.23.0 Hearth (~10,080 commits since v0.22.0, 666 contributors), v0.23.1-v0.23.4, plus daily canaries; the Hearth release notes carry the collision sources; re-checked 2026-11-28 (run 76e1 research, attempt f73a9325): v0.23.5 published 2026-11-28T03:20:13Z (1,262 non-merge commits, 338 merged PRs since v0.23.4 in 3 days) — the target moves per the standing rule and the #79357 fix is confirmed in the release body

### Fix the delta's sole repo-wide lint error
- id: `rm-089` | track: reliability | priority: 96.0 | status: candidate
- signals: reliability.sole_ruff_error:agent/turn_facade_lease.py
- acceptance: (1) `uvx ruff@0.15.22 check .` reports zero findings on the fork's delta tree (the fix is the PEP 585 `dict[...]` annotation spelling at line 47); (2) the delta's focused tests stay green via scripts/run_tests.sh; (3) the ruff job of scripts/check is unblocked on the delta tree
- evidence: reproduced this cycle (run 9e3c assess, attempt 667b034c): repo-wide pinned ruff reports exactly one error — UP006 non-pep585-annotation at agent/turn_facade_lease.py:47:20 — while the 76/76 delta tests pass

### Clear the two JS-lane blockers
- id: `rm-080` | track: reliability | priority: 95.0 | status: candidate
- acceptance: (1) the engines contract is re-pointed at pm's node provisioning (or install.sh regains gates for every engines arm) and tests-js/engines-satisfiable.test.ts passes from a clean checkout without network; (2) the JS & TS lane installs libx11-dev/libxi-dev (or otherwise compiles/skips the x11 monitor) and is green on a main push run
- evidence: campaign-recorded in hermes-agent ROADMAP.md

### Fail closed when the active-session lease claim cannot be verified
- id: `rm-090` | track: reliability | priority: 92.0 | status: candidate
- signals: reliability.fail_open_lease_claim:gateway/run_busy.py
- acceptance: (1) an invariant test is red on base proving a registry outage still admits a gateway turn (the claim swallows its exception and returns None, None while run_inbound proceeds) and green after the claim fails closed or bounded-retries; (2) the TUI twin's documented fail-closed disposition is reconciled with the gateway path — same outage, same answer; (3) suite delta green
- evidence: run 9e3c assess (attempt 667b034c) B1 P1: gateway/run_busy.py:392-394 except-Exception → warning + None, None, while the TUI twin is documented fail-closed

### Refactor 20 high-complexity function(s)
- id: `rm-001` | track: reliability | priority: 90.0 | status: candidate
- signals: reliability.complexity_hot:apps/desktop/electron/main.ts::L1390, reliability.complexity_hot:apps/desktop/electron/main.ts::L1390, reliability.complexity_hot:apps/desktop/electron/main.ts::L1443, reliability.complexity_hot:apps/desktop/electron/main.ts::L1457, reliability.complexity_hot:apps/desktop/electron/main.ts::L1479 (+15 more)
- acceptance: Each flagged function is decomposed below the branch threshold with behavior locked by characterization tests
- evidence: ast-based branch-count check passes at HEAD (full suite green; conductor validation digest validation:v1:<sha> recorded in the shipping PR)

### Guard the roadmap render to tracked signals
- id: `rm-081` | track: reliability | priority: 90.0 | status: candidate
- acceptance: (1) an in-repo guard test parses ROADMAP.md and fails when any signals/acceptance-cited path is untracked or nonexistent (proven red on the pre-fix render, green after); (2) ROADMAP carries tracked-only signals from here on; renderer-side ignore-respecting scan filed to the autonomy stack
- evidence: campaign-recorded in hermes-agent ROADMAP.md

### Independent completion evidence for cron jobs
- id: `rm-091` | track: reliability | priority: 90.0 | status: candidate
- signals: integrity.self_certified_receipt:cron/scheduler.py, integrity.phantom_stamp_tool:cron/completion_evidence.py
- acceptance: (1) receipt minting and digest computation move out of the supervised process (the stamp tool ships in-tree or the trusted-producer claim is removed); (2) a test proves a model-forged [CRON_EVIDENCE] line with a self-computed digest is rejected; (3) the mtime truncation check is retained
- evidence: run 9e3c assess (attempt 667b034c) CE1 P1 (cron/scheduler.py:2578-2590 — the supervised model mints the receipt and is the digest oracle) + CE2 P2 (cron/completion_evidence.py:70-78 cites nrm-executor-completion-stamp.py, "deployed 2026-10-31", which exists nowhere in-tree; the citation's sole mention is its own docstring)

### Cross-platform process-identity domain contracts
- id: `rm-104` | track: reliability | priority: 90.0 | status: candidate
- signals: reliability.macos_epoch_double_count:hermes_cli/process_identity.py, test.domain_contract_inert_on_linux:tests/tui_gateway/test_backend_heartbeat.py
- acceptance: (1) macOS and Windows CI lanes run the posix-marked clock/identity domain-contract tests (the macOS lane is red on the current `_process_create_time_epoch` and green after the fix); (2) a written domain table ({platform × `create_time()` / monotonic read} → epoch | since-boot) lives in hermes_cli/process_identity.py and the two contradictory docstrings (:76-77 vs :135-137) are reconciled; (3) a unit test pins process_birth / _process_create_time_epoch / worker_birth / boot_start against the table on every lane
- evidence: run 76e1 assess (attempt 83a43a8c) F-A: the delta's rm-095 fix is wrong ON macOS — `_process_create_time_epoch` (hermes_cli/process_identity.py:145-155) computes `psutil.boot_time() + create_time(monotonic=True)` but the macOS monotonic read is already epoch-domain (psutil 7.2.2, the version pinned at pyproject.toml:129: `__init__.py:775-785`, `_psosx.py:475-479`, `_common.py:284-296`), so the value is ~2× epoch and the heartbeat pid-reuse fence (tui_gateway/session_reaper.py:595, applied at any freshness :609/:634) would delete live peers' rows nearly every macOS sweep; invisible on the Linux CI host — the delta's own `test_process_create_time_epoch_domain_contract` catches it on macOS only

### Forward-port gateway host-lock identity if adoption slips
- id: `rm-082` | track: reliability | priority: 88.0 | status: candidate
- acceptance: (1) liveness never infers identity from argv substrings; host-lock/boot-epoch decide; (2) invariant tests are red on base for the recycled-PID and post-reboot-refusal cases and green after; (3) gateway/AGENTS.md HX003 guidance is updated to the new doctrine
- evidence: campaign-recorded in hermes-agent ROADMAP.md

### Upstream drift-watch automation
- id: `rm-092` | track: reliability | priority: 88.0 | status: candidate
- acceptance: (1) a scheduled tick (cron or conductor) enumerates upstream releases and tags since the currently-adopted tag via read-only `gh api` and appends a bounded, citation-backed delta summary to the adoption roadmap item; (2) the tick alarms loudly on auth or network failure rather than silently skipping; (3) one full cycle is proven with recorded output on a run tree; (4) the tick mines the compare-window commit list, not the release body (v0.23.5 defers curated notes to v0.24.0), and covers the MCP specification and ACP feeds alongside the upstream repo
- evidence: the 2026-11-26 research phase (run 9e3c, attempt 283aa242) reproduced the entire drift by hand — the v0.22.2 target had aged 8 stable releases (through v0.23.4) unnoticed; the substrate already exists (cron/jobs.py, hermes_cli/update_cmd_fleet_*.py); drift recurred within 48h of that hand check — v0.23.5 published 2026-11-28T03:20:13Z, 3 days after v0.23.4 (run 76e1 research, attempt f73a9325), and the same pass re-checked MCP spec (2026-07-28, unchanged) and mcp 2.3.0 (current)

### Add real coverage for genuinely untested tracked modules
- id: `rm-083` | track: reliability | priority: 85.0 | status: candidate
- acceptance: a fresh tracked-tree scan produces the cohort of modules with no corresponding test file (listed in the PR); every cohort module gains a test file with at least one passing test run via scripts/run_tests.sh; suite delta green
- evidence: campaign-recorded in hermes-agent ROADMAP.md

### Prompt-cache-loss guard for the autonomy stack
- id: `rm-093` | track: reliability | priority: 85.0 | status: candidate
- acceptance: (1) an invariant test is red on a change that silently breaks per-conversation prompt caching (mid-conversation system-prompt mutation, toolset swap, or per-turn provider routing that re-keys the prefix) and green on base; (2) the assertion rides a prefix-hash or request-capture seam, never real token spend; (3) wired into scripts/check or a CI lane so a landing change cannot regress it
- evidence: root AGENTS.md declares the caching invariant with no automated guard in-tree; upstream hermes-agent now ships per-turn cache-loss disclosure for effort routers in its catalog — the failure class is real in production (run 9e3c research, attempt 283aa242)

### Scope-preserving degraded-mode fallbacks for profile-scoped state reads
- id: `rm-105` | track: reliability | priority: 84.0 | status: candidate
- signals: isolation.scope_dropping_fallback:hermes_state_telegram.py
- acceptance: (1) a multiplex-shaped invariant test (one row per profile, same user) proves the degraded path never surfaces another profile's sessions — red on base for the telegram listing; (2) `list_unlinked_telegram_sessions_for_user`'s OperationalError fallback keeps the profile-scope predicate and drops only the bindings-table clause; (3) a census of OperationalError fallbacks that re-run narrower queries is dispositioned in the PR
- evidence: run 76e1 assess (attempt 83a43a8c) F-C: hermes_state_telegram.py:380-388 drops BOTH the profile clause and the unlinked filter in its fallback, contradicting its own #76423 isolation promise (the file carries 9 profile-scoped predicates); upstream v0.23.5 (2026-11-28) landed the same integrity class as a fix family ("a long series of fixes that keep plugin work bound to the right profile when a profile is renamed, moved or removed" — run 76e1 research, attempt f73a9325)

### Pair full-suite validation logs with a serial failure classification
- id: `rm-094` | track: reliability | priority: 82.0 | status: candidate
- acceptance: (1) every full-suite validation run ships its logs together with either a serial rerun of the failing set or a recorded environmental-vs-tree classification; (2) the runner's cgroup-aware worker cap is visible in the log header (the observed red set was produced at -j16 under pids.max=512 while the host now auto-caps at 6); (3) the classification names each failure's disposition
- evidence: run 9e3c assess (attempt 667b034c): in-tree validation logs record 64 failing files plus 10 fixture-ERROR, 2 never-collected and 3 ModuleNotFoundError with no classification; a serial rerun proved the headline failure green (3/3 in 12.2s)

### Decompose tracked complexity hots
- id: `rm-084` | track: reliability | priority: 80.0 | status: candidate
- acceptance: flagged functions decompose below the branch threshold with characterization tests locking behavior; auxiliary_client.py shrinks or carries an explicit per-unit offset plan under the code-health ratchet rules
- evidence: campaign-recorded in hermes-agent ROADMAP.md

### Same-domain pid-reuse fence in gateway heartbeat reclaim
- id: `rm-095` | track: reliability | priority: 80.0 | status: candidate
- signals: reliability.clock_domain_mismatch:tui_gateway/session_reaper.py, test.same_domain_fixture:tests/tui_gateway/test_backend_heartbeat.py
- acceptance: (1) the pid-reuse fence compares same-domain values per platform (or platform-gates the reuse branch) instead of comparing process_birth's monotonic create_time against wall-clock started_at; (2) the reuse-row test plants wall-clock-domain started_at and is red on the mismatch; (3) platforms("posix") runs stay green
- evidence: run 9e3c assess (attempt 667b034c) D2+NA: production stamps started_at from wall-clock _gateway_started_at (tui_gateway/session_reaper.py:524-529, used at :539) while :566 compares process_birth (monotonic on macOS, tui_gateway/process_identity.py:66-88) — the reuse branch is dead on macOS; the test (:156, :163) plants started_at from _process_create_time itself, so the mismatch is structurally untestable today

### Bound and guard the gateway exit path
- id: `rm-096` | track: reliability | priority: 78.0 | status: candidate
- signals: reliability.unbounded_signal_write:tui_gateway/session_reaper.py, reliability.reentrant_handler:tui_gateway/session_reaper.py
- acceptance: (1) the receipt-time heartbeat DELETE is bounded (patience at most 1s, or moved onto the flush worker's head) with a test red on a 20s-blocking write ahead of the 5s-bounded flush; (2) a second SIGTERM during the flush window is a no-op (test red on base: duplicate exit-flush worker today); (3) the refresher upsert cannot resurrect the own row after the receipt-time clear; (4) the exit-flush test file resets the fence globals between tests — a test that exercises the real stop path leaves `_own_row_cleared` set process-wide (tests/tui_gateway/test_serve_exit_flush.py:461-475) so any later or reordered refresher test silently no-ops (run 76e1 assess, attempt 83a43a8c, F-B)
- evidence: run 9e3c assess (attempt 667b034c) F2 (tui_gateway/session_reaper.py:165 — DELETE under the plain write lock, patience 20s, before the 5s _EXIT_FLUSH_BUDGET_S flush; a Docker 10s stop grace SIGKILLs first), D5 (:150-188 no reentrancy guard), D6 (:619-667 refresher upsert)

### Remote-config writes outside the backend lock
- id: `rm-097` | track: reliability | priority: 77.0 | status: candidate
- signals: reliability.patch_under_lock:plugins/config_backends/remote/backend.py
- acceptance: (1) the PATCH (and its 409-path re-read) runs outside `st.lock` under the `st.installed` re-check guard, mirroring the documented GET shape — a test is red on base showing concurrent profile-config reads blocked up to the 15s HTTP timeout per call; (2) the locked-key-drop note routes through notes instead of printing to stderr under the lock; (3) suite delta green
- evidence: run 9e3c assess (attempt 667b034c) N1 (plugins/config_backends/remote/backend.py:592-596) + N2 (:662); the module's own _log_notes docstring documents the log-under-backend-lock hazard

### ACP v2 gap decision and the three untested acp_adapter modules
- id: `rm-098` | track: reliability | priority: 76.0 | status: candidate
- signals: reliability.no_tests:acp_adapter/elicitation.py, reliability.no_tests:acp_adapter/gateway_reply.py, reliability.no_tests:acp_adapter/__main__.py
- acceptance: (1) behavior tests exist for the three modules (red-on-base contracts, not smoke); (2) a written v2-gap decision record covers wire strictness (no JSON-RPC batches, required error codes), replay_complete, idempotencyKey, background work and child sessions, with an adoption timing; (3) the decision lives with the editor-surface docs
- evidence: tests/acp_adapter carries ~95 files but none named for the three modules rm-002 flags; ACP v2 moved Draft to Preview 2026-11-20 (agentclientprotocol.com) and the ACP Registry (zed.dev, 2026-01) is the distribution layer for agent CLIs — protocol rot on the editor seam compounds quietly (run 9e3c research, attempt 283aa242)

### Adopt the plugin-OAuth hardening family and close the credential_pool refresh lock-order P3
- id: `rm-106` | track: reliability | priority: 76.0 | status: candidate
- signals: concurrency.oauth_refresh_lock_order:agent/credential_pool.py
- acceptance: (1) the upstream v0.23.5-window OAuth pinning family ("plugin OAuth entries that can pin their redirect URI") is adopted, or forward-ported if adoption slips (as rm-082 did for host-lock); (2) the fork's open P3 is closed in the same unit — anthropic/plugin-hook OAuth refresh runs the cross-process `_auth_store_lock` and a network POST inside the in-process `self._lock` (the deferral covers only codex/xai: `_SINGLE_USE_REFRESH_PROVIDERS`, agent/credential_pool.py:911, vs :1474): extend the deferral or bound the lock hold; (3) a behavior-contract test red on base proves a refresh round-trip holds the pool lock
- evidence: #21381 pass-28 record (2026-11-25) with exact loci (agent/credential_pool.py:911, :1474, :1972-1973, :2095-2099); upstream v0.23.5 release notes (2026-11-28, run 76e1 research, attempt f73a9325) ship the OAuth family on the same surface; anthropic pinned at pyproject.toml:236

### MCP 2026-07-28 client parity: InputRequiredResult
- id: `rm-099` | track: reliability | priority: 75.0 | status: candidate
- signals: standards.feature_gap:tools/mcp_tool.py
- acceptance: (1) when a remote MCP server answers tools/call with InputRequiredResult, the client surfaces a consent-gated form (reusing the elicitation consent path) and retries with inputResponses and requestState; (2) contract tests run against a fixture server; (3) unattended-mode timeout behavior is defined and tested
- evidence: zero in-tree references to InputRequiredResult while the pinned mcp==2.3.0 ships the type (verified in the live venv, run 9e3c research attempt 283aa242); the MCP spec revision 2026-07-28 defines the multi-round flow; client-side elicitation with consent gating already exists (tools/mcp_tool_events.py)

### Provider SDK major-line upgrade lanes
- id: `rm-100` | track: reliability | priority: 74.0 | status: candidate
- acceptance: (1) openai 2.54 to 3.x and anthropic 0.125 to 2.x each run green behind provider A/B lanes before the pin moves; (2) the upper-bounds pinning policy is respected and pydantic rides as a patch bump; (3) sequenced after rm-078 so the lanes themselves are green
- evidence: PyPI latest checks 2026-11-26 (run 9e3c research, attempt 283aa242): openai 3.60.0 against the pinned 2.54.0; anthropic 2.14.0 against the pinned 0.125.0; pydantic 2.14.4 against 2.14.1; mcp 2.3.0 already current; re-checked 2026-11-28 (run 76e1 research, attempt f73a9325): unchanged, and psutil 7.2.2 is pinned==latest (pyproject.toml:129)

### Move fork updates to upstream release channels
- id: `rm-085` | track: reliability | priority: 70.0 | status: candidate
- acceptance: fork update docs describe channel selection and rollback; an update dry-run follows the release tag without a stitch commit
- evidence: campaign-recorded in hermes-agent ROADMAP.md

### Default-deny sandbox posture for unattended profiles
- id: `rm-101` | track: reliability | priority: 70.0 | status: candidate
- acceptance: (1) a config-gated posture (workspace-write, network-deny unless per-run allowlist) applies to unattended profiles; (2) per-backend behavior-contract tests prove writes outside the workspace and undeclared network are refused; (3) sequenced against the upstream bubblewrap-sandbox plugin direction — adopt, do not fork a variant
- evidence: the agent-CLI ecosystem converged on default-deny (Codex ships sandbox-on-by-default with no network; Gemini offers Seatbelt/Docker/Podman/gVisor) — run 9e3c research, attempt 283aa242; this fork runs unattended campaign turns, the strongest case for the posture, and tools/environments/ backends are already in-tree

### Post-adoption capability shortlist
- id: `rm-086` | track: reliability | priority: 60.0 | status: candidate
- acceptance: acp_adapter ImportErrors eliminated from the full-suite census; each capability decision recorded with its upstream issue/PR ref and a fork-fit note, as an ordered adoption-gated queue: gateway-owns-every-conversation (#106742, #140334 — aligns the HX002 seams), pluggable delegation (#142563, #143423 — interops the turn-lease delegation battery), cron prompt-cache sharing and token diet (#139876, #144177), paid-MCP-tool price tags and spend limits (#142470, #143780), curator lock (#147557 — sibling of the rm-081 guard family), webapp (#141864), terminal inline images and /rewind (#147293, #144937), plus the v0.23.5-window additions (run 76e1 research, attempt f73a9325): OSC 7577 program resume (CLI/TUI), read_file negative-offset tails and search_files whole-answer disclosure, the bounded default-plugins preflight before gateway start (strongest fork-fit: unattended campaigns), plugin API surfaces (turn origin, session-creation mode, cron scheduling, gateway silence helpers)
- evidence: campaign-recorded in hermes-agent ROADMAP.md; PR refs from the upstream v0.23.0 Hearth release notes (run 9e3c research, attempt 283aa242)

### CLI and web-router P2 pair
- id: `rm-102` | track: reliability | priority: 60.0 | status: candidate
- signals: dx.exit_code_unmapped:hermes_cli/tools_config_mcp.py, security.guard_coverage:hermes_cli/web_routers/git.py
- acceptance: (1) a fully-rejected `hermes tools enable|disable` invocation exits non-zero (test red on base: rejected or failed targets currently print to stdout and exit 0 while the valid subset is saved); (2) the git router's hosted-fs read guard covers every route or is centralized in the router factory (currently 4 guarded sites across 21 routes)
- evidence: run 9e3c assess (attempt 667b034c) B2 verified end-to-end (hermes_cli/tools_config_mcp.py returns None; callers hermes_cli/main_agent_cmds.py:110 and hermes_cli/cli_commands_session_tools.py:293/296 ignore it) + B42 re-counted

### Pinned-lint ratchet refresh lane (ruff 0.15.22 → 0.17.x)
- id: `rm-107` | track: reliability | priority: 55.0 | status: candidate
- signals: toolchain.pinned_ruff_aged:pyproject.toml
- acceptance: (1) the ruff pin (pyproject.toml:574) moves behind an A/B lane that runs old+new pins and diffs findings; (2) each new finding is fixed or carries `# health: allow <RULE> -- <why>` per AGENTS.md; (3) scripts/check and CI lanes are green on the new pin and roadmap acceptance criteria re-cite it
- evidence: PyPI latest 0.17.6 vs the pinned 0.15.22 (checked 2026-11-28, run 76e1 research, attempt f73a9325) — two minor lines of new checks are aging out of the gate every roadmap acceptance cites (`uvx ruff@0.15.22`, ROADMAP rm-089)

### Turn-lease registry hygiene pair
- id: `rm-103` | track: reliability | priority: 45.0 | status: candidate
- signals: reliability.predicate_in_txn:hermes_state_compression.py, maintainability.dead_ref_leak:agent/turn_facade_lease.py
- acceptance: (1) the sweep's extra-dead-holder predicate is judged outside the write txn or its lock acquisition is bounded (test red on a starved writer); (2) the live-turn-lease registry prunes dead weakrefs in the sweep predicate (growth test red on base); (3) both invariant tests green after
- evidence: run 9e3c assess (attempt 667b034c) F3 (hermes_state_compression.py:107 — predicate evaluated inside the write txn, sweep entry :891) + F4 (agent/turn_facade_lease.py:47-49 — unregister fires only from release :171 and stop_refresher :153)

### Two low-severity cleanups
- id: `rm-087` | track: reliability | priority: 40.0 | status: candidate
- acceptance: the fallback names an uploadable artifact (or the handoff JSON provably exists at the tag path); the next AGENTS.md addition routes to an area file and the hub stays under cap
- evidence: campaign-recorded in hermes-agent ROADMAP.md

## Closed items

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
- `rm-088` Refresh stale top-level documentation — done

<!-- managed by hermes-roadmap render; do not edit by hand -->
