<!-- development-graph-sha256: 583b58b0d4bde034d51bb088ffa902254fd105dba876d5055e28f793ba00db67 -->
<!-- Generated from canonical JSON. Do not edit by hand. -->
# Qwen4 RunPod Serverless

Deliver a local Git repository for reproducing the verified Qwen4 512K A40 Serverless setup on Windows and Linux.

## Graph metadata

| Field | Value |
|---|---|
| Graph ID | `qwen4-runpod-serverless` |
| Graph version | `2` |
| Schema version | `1` |
| Status | `draft` |
| Project | qwen4-runpod-serverless |
| Project root | `.` |
| Context version | `verified-revision-4-profile-and-local-repo-history` |
| Templates | change |
| Entry nodes | inspect |
| Terminal nodes | finish |
| Canonical checksum | `583b58b0d4bde034d51bb088ffa902254fd105dba876d5055e28f793ba00db67` |

## Flow

```mermaid
flowchart TD
    n_inspect[["Inspect\\n(operation / planned)"]]
    n_specify{"Specify\\n(decision / planned)"}
    n_implement["Implement\\n(work / planned)"]
    n_verify(["Verify\\n(verification / planned)"])
    n_finish["Finish\\n(work / planned)"]
    n_inspect -- "consumes" --> n_specify
    n_specify -- "consumes" --> n_implement
    n_implement -- "consumes" --> n_verify
    n_verify -- "consumes" --> n_finish
    n_verify -. "feedback <= 2" .-> n_implement
```

## Nodes

| ID | Type | State | Executor | Goal | Outputs |
|---|---|---|---|---|---|
| `inspect` | `operation` | `planned` | agent: repository operator | Identify the verified RunPod profile and Git repository sharing workflow. | .development-graph/evidence/source-profile.json |
| `specify` | `decision` | `planned` | agent: repository operator | Bind both launchers and the settings guide to the same profile. | .development-graph/evidence/implementation-scope.json |
| `implement` | `work` | `planned` | agent: repository operator | Create the Windows and Linux launchers, shared profile, and settings guide. | runpod-endpoint.json, verified-manifest.json, weights.sha256, Deploy-RunPod.ps1, deploy-runpod.py, README.md, AGENTS.md, .gitignore, .gitattributes |
| `verify` | `verification` | `planned` | agent: repository operator | Verify the launchers, profile fidelity, and documented commands. | .development-graph/evidence/launcher-verification.json |
| `finish` | `work` | `planned` | agent: repository operator | Commit the verified portable repository locally. | .development-graph/evidence/repository-delivery.json |

## Edges

| ID | From | Type | To | Condition | Artifacts | Bound / exit |
|---|---|---|---|---|---|---|
| `inspect-to-specify` | `inspect` | `consumes` | `specify` | Upstream acceptance evidence is current and verified. | .development-graph/evidence/source-profile.json | — |
| `specify-to-implement` | `specify` | `consumes` | `implement` | Upstream acceptance evidence is current and verified. | .development-graph/evidence/implementation-scope.json | — |
| `implement-to-verify` | `implement` | `consumes` | `verify` | Upstream acceptance evidence is current and verified. | runpod-endpoint.json, verified-manifest.json, weights.sha256, Deploy-RunPod.ps1, deploy-runpod.py, README.md, AGENTS.md, .gitignore, .gitattributes | — |
| `verify-to-finish` | `verify` | `consumes` | `finish` | Upstream acceptance evidence is current and verified. | .development-graph/evidence/launcher-verification.json | — |
| `verify-feedback-to-implement` | `verify` | `feedback` | `implement` | Acceptance evidence identifies a correctable failure. | .development-graph/evidence/launcher-verification.json | max 2; Verification passes or two repair traversals exhaust and escalate to human review. |

## Node contracts

### `inspect` — Inspect

- Goal: Identify the verified RunPod profile and Git repository sharing workflow.
- Executor instructions: Identify the verified RunPod profile and Git repository sharing workflow.
- Inputs: —
- Resources: —
- Permissions: read [external:verified-runpod-profile, external:local-git-project-history]; write [.development-graph/evidence/source-profile.json]; external [—]; destructive `false`
- Execution: max `2` attempt(s), `30` minute(s); Every acceptance criterion has durable evidence.
- Side effects: `reversible` — Writes the declared files and local graph evidence.
- Rollback: Revert only files written by this node using the reviewed graph transaction or Git history.
- Approval required: `false`
- Acceptance:
  - `evidence-accepted` (artifact): Evidence identifies the pinned model assets, live serverless profile, direct route, and earlier repository pattern. Evidence: `.development-graph/evidence/source-profile.json`

### `specify` — Specify

- Goal: Bind both launchers and the settings guide to the same profile.
- Executor instructions: Bind both launchers and the settings guide to the same profile.
- Inputs: .development-graph/evidence/source-profile.json
- Resources: —
- Permissions: read [.development-graph/evidence/source-profile.json]; write [.development-graph/evidence/implementation-scope.json]; external [—]; destructive `false`
- Execution: max `2` attempt(s), `30` minute(s); Every acceptance criterion has durable evidence.
- Side effects: `reversible` — Writes the declared files and local graph evidence.
- Rollback: Revert only files written by this node using the reviewed graph transaction or Git history.
- Approval required: `false`
- Acceptance:
  - `evidence-accepted` (review): The local repository scope specifies portable inputs, create semantics, and observable acceptance. Evidence: `.development-graph/evidence/implementation-scope.json`

### `implement` — Implement

- Goal: Create the Windows and Linux launchers, shared profile, and settings guide.
- Executor instructions: Create the Windows and Linux launchers, shared profile, and settings guide.
- Inputs: .development-graph/evidence/implementation-scope.json
- Resources: repository-worktree
- Permissions: read [.development-graph/evidence/implementation-scope.json]; write [runpod-endpoint.json, verified-manifest.json, weights.sha256, Deploy-RunPod.ps1, deploy-runpod.py, README.md, AGENTS.md, .gitignore, .gitattributes]; external [—]; destructive `false`
- Execution: max `2` attempt(s), `30` minute(s); Every acceptance criterion has durable evidence.
- Side effects: `reversible` — Writes the declared files and local graph evidence.
- Rollback: Revert only files written by this node using the reviewed graph transaction or Git history.
- Approval required: `false`
- Acceptance:
  - `evidence-accepted` (artifact): Both launchers consume one JSON profile, preview by default, and create only when explicitly applied. Evidence: `Deploy-RunPod.ps1, deploy-runpod.py, runpod-endpoint.json, and README.md`

### `verify` — Verify

- Goal: Verify the launchers, profile fidelity, and documented commands.
- Executor instructions: Verify the launchers, profile fidelity, and documented commands.
- Inputs: runpod-endpoint.json, verified-manifest.json, weights.sha256, Deploy-RunPod.ps1, deploy-runpod.py, README.md, AGENTS.md, .gitignore, .gitattributes
- Resources: —
- Permissions: read [runpod-endpoint.json, verified-manifest.json, weights.sha256, Deploy-RunPod.ps1, deploy-runpod.py, README.md, AGENTS.md, .gitignore, .gitattributes]; write [.development-graph/evidence/launcher-verification.json]; external [—]; destructive `false`
- Execution: max `2` attempt(s), `30` minute(s); Every acceptance criterion has durable evidence.
- Side effects: `reversible` — Writes the declared files and local graph evidence.
- Rollback: Revert only files written by this node using the reviewed graph transaction or Git history.
- Approval required: `false`
- Acceptance:
  - `evidence-accepted` (artifact): Both platforms produce matching payloads, reject invalid input, and send exactly one correctly scoped mocked create request on apply. Evidence: `.development-graph/evidence/launcher-verification.json`

### `finish` — Finish

- Goal: Commit the verified portable repository locally.
- Executor instructions: Commit the verified portable repository locally.
- Inputs: .development-graph/evidence/launcher-verification.json
- Resources: repository-worktree
- Permissions: read [.development-graph/evidence/launcher-verification.json]; write [.development-graph/evidence/repository-delivery.json, .git/]; external [—]; destructive `false`
- Execution: max `2` attempt(s), `30` minute(s); Every acceptance criterion has durable evidence.
- Side effects: `reversible` — Records the local Git commit and delivery evidence.
- Rollback: Revert only files written by this node using the reviewed graph transaction or Git history.
- Approval required: `false`
- Acceptance:
  - `evidence-accepted` (artifact): The local Git commit contains both launchers, the validated graph and the settings guide, with a clean worktree and no account-specific credentials. Evidence: `.development-graph/evidence/repository-delivery.json`

## Assumptions

- None declared.

## Risks

- None declared.

## Provenance and validation

Project instructions: none declared.

Canonical source: `development-graph.json`

Run these commands from the `graph-development` skill root after setting `PROJECT_ROOT` to this project's root:

```bash
: "${PROJECT_ROOT:?set PROJECT_ROOT to this project directory}"
python3 scripts/validate_graph.py "$PROJECT_ROOT/development-graph.json"
python3 scripts/render_graph.py "$PROJECT_ROOT/development-graph.json" --output "$PROJECT_ROOT/development-graph.md"
python3 scripts/validate_graph.py "$PROJECT_ROOT/development-graph.json" --markdown "$PROJECT_ROOT/development-graph.md"
```
