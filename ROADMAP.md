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

### Adopt upstream v0.23.5 release-tag lineage (supersedes the v0.22.2 wording)
- id: `rm-079` | track: reliability | priority: 98.0 | status: candidate
- acceptance: (1) the v0.23.5 release tag merges (never v0.22.1; v0.22.2 long bypassed — the fork tree at 428a62e63b5 is 1681 commits / 3974 files behind origin/main 58957b1f8f5, which is itself 2420 commits / 2519 files behind the locally-held v0.23.5 tag); (2) every collision has a documented resolution before merge: the persistence/ package restructure (persistence/sqlite 125 files + persistence/core + tests/persistence_sqlite 389 files + hermes_cli/backend_migration_marker.py) vs the fork's hermes_state*.py facade+sibling layout; agent/prompt_cache_lifecycle/ vs the fork's own caching invariant tooling; the ~422-commit plugin-catalog campaign; the gateway hardening family (fix(gateway) 208); agent/monitoring/, agent/output_budget_timeout.py, agent/gemini_model_family.py; gateway/session_presence.py, cron/scheduler_session_cleanup.py; the contributors/emails directory (119 files); sessions.auto_prune and tool-rename collisions from the v0.22.x list; one-gateway-per-machine multiplex vs HX002 profile-binding seams; pm-owned envs; Python 3.14 runtime; (3) fork features rebased and green: turn-lease focused battery + delegation-stack tests; (4) full_tests differential under the sanctioned CI A/B shape (patch-identical mirror PRs, census union; the v0.21.7 baseline of ~534 CI failures must not grow on the fork-delta leg)
- evidence: campaign-recorded in hermes-agent ROADMAP.md; run adbe3788 research attempt 9be33f99641a4e5d999d9e9329ac395d (spool evidence/9be33f99.../research-notes.md: tag census, diffstat, theme counts)

### One pidns-aware owner identity for every liveness row
- id: `rm-091` | track: reliability | priority: 96.0 | status: candidate
- signals: reliability.pidns_blind:agent/turn_facade_lease.py, reliability.pidns_blind:tui_gateway/session_reaper.py, reliability.pidns_blind:hermes_state_common.py (predicate :49,72-76 matches pid NUMBER only, never the :pidns= stamp; heartbeat fence :545-568,630-639 is bare nodename equality + local-pid probing; gateway_heartbeats schema :703-710 carries no namespace)
- acceptance: (1) a shared owner-identity helper (pid + pidns token + birth epoch) is minted from hermes_state_pidns.py and stamped/compared by session_turn_leases holders, gateway_heartbeats rows and both reclaim fences; (2) red-on-base tests prove a pid-number collision across namespaces cannot reclaim a live foreign holder's lease row or heartbeat row; (3) prune_stale_heartbeats (hermes_state_gateway.py:1019-1030, tests-only caller) is removed or gains an in-tree consumer; (4) website/docs gains the operational reference for the heartbeat/lease reclaim fences (what a stale row now proves, HERMES_GATEWAY_HEARTBEAT_REFRESH_S semantics including register-once expiry at 180s)
- evidence: run adbe3788 assess findings F-2, F-7, F-8 (spool evidence/d5c2f717.../delta-findings.txt); research candidate R-8

### Clear the two JS-lane blockers
- id: `rm-080` | track: reliability | priority: 95.0 | status: candidate
- acceptance: (1) the engines contract is re-pointed at pm's node provisioning (or install.sh regains gates for every engines arm) and tests-js/engines-satisfiable.test.ts passes from a clean checkout without network; (2) the JS & TS lane installs libx11-dev/libxi-dev (or otherwise compiles/skips the x11 monitor) and is green on a main push run
- evidence: campaign-recorded in hermes-agent ROADMAP.md

### State.db contention standard and busy-class canary
- id: `rm-093` | track: reliability | priority: 93.0 | status: candidate
- signals: reliability.sqlite_busy_class: upstream #589 (62881397494) + #590 (58957b1f8f5) 'ride out transient SQLITE_BUSY on dispatch-critical ledger writes / waiter probe and settlement writes'; hermes_state.py:495-510 patience tiers (0.5s/20s/60s) with per-callsite folklore; assess F-1/F-4 freeze shapes
- acceptance: (1) developer-guide doctrine names the write-patience tiers, which paths may block under which locks, and the lock-nesting rule that no Python object lock is acquired inside a store write transaction; (2) a canary test stages concurrent writers (cron ledger write + lease refresh + heartbeat upsert + compression commit + housekeeping sweep) on one store and asserts no cross-writer freeze past the documented budgets; (3) the upstream #589/#590 busy-ride-out patterns are ported or verified equivalent on the fork's cron paths
- evidence: run adbe3788 research candidate R-7 (spool evidence/9be33f99.../research-notes.md); assess findings F-1/F-4

### Refactor 20 high-complexity function(s)
- id: `rm-001` | track: reliability | priority: 90.0 | status: candidate
- signals: reliability.complexity_hot:apps/desktop/electron/main.ts::L1390, reliability.complexity_hot:apps/desktop/electron/main.ts::L1390, reliability.complexity_hot:apps/desktop/electron/main.ts::L1443, reliability.complexity_hot:apps/desktop/electron/main.ts::L1457, reliability.complexity_hot:apps/desktop/electron/main.ts::L1479 (+15 more)
- acceptance: Each flagged function is decomposed below the branch threshold with behavior locked by characterization tests
- evidence: ast-based branch-count check passes at HEAD (full suite green; conductor validation digest validation:v1:<sha> recorded in the shipping PR)

### Guard the roadmap render to tracked signals
- id: `rm-081` | track: reliability | priority: 90.0 | status: candidate
- acceptance: (1) an in-repo guard test parses ROADMAP.md and fails when any signals/acceptance-cited path is untracked or nonexistent (proven red on the pre-fix render, green after); (2) ROADMAP carries tracked-only signals from here on; renderer-side ignore-respecting scan filed to the autonomy stack
- evidence: campaign-recorded in hermes-agent ROADMAP.md

### Forward-port gateway host-lock identity if adoption slips
- id: `rm-082` | track: reliability | priority: 88.0 | status: candidate
- acceptance: (1) liveness never infers identity from argv substrings; host-lock/boot-epoch decide; (2) invariant tests are red on base for the recycled-PID and post-reboot-refusal cases and green after; (3) gateway/AGENTS.md HX003 guidance is updated to the new doctrine
- evidence: campaign-recorded in hermes-agent ROADMAP.md

### Add real coverage for genuinely untested tracked modules
- id: `rm-083` | track: reliability | priority: 85.0 | status: candidate
- acceptance: a fresh tracked-tree scan produces the cohort of modules with no corresponding test file (listed in the PR); every cohort module gains a test file with at least one passing test run via scripts/run_tests.sh; suite delta green
- evidence: campaign-recorded in hermes-agent ROADMAP.md

### Plan persistence/ package parity as the adoption collision seam
- id: `rm-094` | track: reliability | priority: 85.0 | status: candidate
- signals: reliability.layout_divergence:parent persistence/sqlite (125 files) + persistence/core (14) + tests/persistence_sqlite (389 files) + hermes_cli/backend_migration_marker.py vs the fork's hermes_state*.py facade+sibling layout (no persistence/ dir in this tree); hermes_state* is the SQLITE_BUSY contention zone (rm-093 signals)
- acceptance: (1) the fork adopts the parent's persistence package layout or forward-ports the backend_migration_marker contract as part of rm-079's collision resolution, with the turn-lease + compression test battery as the behavior lock; (2) after the migration plan lands, no new hermes_state* sibling growth (code-health ratchet rules); (3) a written collision map pairs each fork sibling to its upstream persistence/ counterpart
- evidence: run adbe3788 research candidates R-1/R-2 (spool evidence/9be33f99.../research-notes.md: new-dir census)

### Decompose tracked complexity hots
- id: `rm-084` | track: reliability | priority: 80.0 | status: candidate
- acceptance: flagged functions decompose below the branch threshold with characterization tests locking behavior; auxiliary_client.py shrinks or carries an explicit per-unit offset plan under the code-health ratchet rules
- evidence: campaign-recorded in hermes-agent ROADMAP.md

### MCP 2026-07-28 obligations audit
- id: `rm-095` | track: reliability | priority: 75.0 | status: candidate
- signals: standards.mcp_2026_07_28:pyproject.toml:415-431 pins mcp==2.3.0 which already implements revision 2026-07-28 (tools/mcp_tool.py:81), but the revision deprecates Roots/Sampling/Logging (SEP-2577), removes ping/logging/setLevel and SSE resumability, deprecates OAuth 2.0 DCR in favor of Client ID Metadata Documents, and requires credentials keyed by authorization-server issuer (SEP-2352)
- acceptance: (1) tools/mcp_tool.py + tools/mcp_oauth_manager.py + plugin-catalog MCP servers are audited for deprecated-feature usage (roots, sampling, logging, DCR) and the audit is recorded; (2) stored MCP OAuth credentials are keyed by issuer and never reused across authorization servers (SEP-2352), with an invariant test; (3) the catalog admission checklist carries a '2026-07-28-clean' gate
- evidence: run adbe3788 research candidate R-3 (spool evidence/9be33f99.../research-notes.md: spec changelog fetch 2026-11-28, modelcontextprotocol.io/specification/2026-07-28/changelog)

### Deterministic toolset ordering and MCP CacheableResult caching
- id: `rm-096` | track: reliability | priority: 72.0 | status: candidate
- signals: standards.cache_affordance:spec minor changes 3+5 — servers SHOULD return tools/list deterministically for client-side caching and LLM prompt-cache hit rates; CacheableResult ttlMs/cacheScope standardizes list caching; per-conversation prompt caching is this repo's stated #1 invariant while every model tool is sent on every call
- acceptance: (1) an invariant test pins the advertised toolset's deterministic ordering across calls (ordering stability = cache-hit precondition); (2) the MCP client honors CacheableResult ttlMs for tools/list (and other list results) instead of re-listing remote servers every turn; (3) no toolset-order mutation lands without a test update
- evidence: run adbe3788 research candidate R-4 (spool evidence/9be33f99.../research-notes.md)

### Move fork updates to upstream release channels
- id: `rm-085` | track: reliability | priority: 70.0 | status: candidate
- acceptance: fork update docs describe channel selection and rollback; an update dry-run follows the release tag without a stitch commit
- evidence: campaign-recorded in hermes-agent ROADMAP.md

### Provider-native context editing as a compression-ladder rung
- id: `rm-097` | track: reliability | priority: 65.0 | status: candidate
- signals: capability.context_editing:Anthropic server-side strategies clear_tool_uses_20250919 / clear_thinking_20251015 (applied before the prompt reaches the model, client keeps full history — matching the fork's transcript-as-truth); documented prompt-cache interactions (clear_at_least, thinking-keep preserves the cache); per-model-class thinking defaults differ; upstream parent built agent/prompt_cache_lifecycle/ for the same class
- acceptance: (1) config-gated provider-native context-editing strategies run in the compression ladder (Anthropic first) with cache-cost-aware thresholds, summary compaction kept as the cross-provider fallback; (2) the model catalog carries the per-model-class thinking defaults; (3) the compression battery proves the transcript is never locally mutated by the new rung; (4) upstream's agent/prompt_cache_lifecycle/ is evaluated for reuse when rm-079 adoption lands
- evidence: run adbe3788 research candidate R-5 (spool evidence/9be33f99.../research-notes.md: platform.claude.com/docs/en/build-with-claude/context-editing fetch 2026-11-28)

### Post-adoption capability shortlist
- id: `rm-086` | track: reliability | priority: 60.0 | status: candidate
- acceptance: acp_adapter ImportErrors eliminated from the full-suite census; each capability decision recorded with its upstream issue ref and a fork-fit note
- evidence: campaign-recorded in hermes-agent ROADMAP.md

### Sequenced provider-SDK major refresh
- id: `rm-098` | track: reliability | priority: 55.0 | status: candidate
- signals: dependency.sdk_drift:repo pins openai==2.54.0 (pyproject.toml:40) and anthropic==0.125.0 (CVE-2026-34450/34452-driven) while PyPI latest fetched 2026-11-28 is openai 3.60.0 / anthropic 2.14.0 — both provider SDK lines a MAJOR behind; re-opens the superseded rm-013 with current evidence
- acceptance: (1) per-adapter migrations to the current SDK majors land behind the existing provider test batteries (agent/<provider> families) with characterization tests red on base; (2) uv.lock + pm lock updated per the pinning policy with CVE rationale comments preserved; (3) no provider adapter retains a call path that only exists on the old major
- evidence: run adbe3788 research candidate R-6 (spool evidence/9be33f99.../research-notes.md: live pypi.org fetches)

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
- `rm-089` Land the staged battery/lint repairs at the run's pinned base — done
- `rm-090` Fix the turn-lease orphan-sweep lock-order inversion — done
- `rm-092` Close the heartbeat exit-path races — done

<!-- managed by hermes-roadmap render; do not edit by hand -->
