<!-- development-graph-sha256: dd8469bdc476b42d244c198b6b8021eaf406bebcfc2d12be6884d6a5cc0c122d -->
<!-- Generated from canonical JSON. Do not edit by hand. -->
# Qwen4 RunPod Serverless

Reproduce the verified Qwen4 512K Serverless deployment and manage owner-authorized public releases of the portable repository.

## Graph metadata

| Field | Value |
|---|---|
| Graph ID | `qwen4-runpod-serverless` |
| Graph version | `4` |
| Schema version | `1` |
| Status | `draft` |
| Project | qwen4-runpod-serverless |
| Project root | `.` |
| Context version | `public-author-badges-and-scaling` |
| Templates | change |
| Entry nodes | inspect, review-public-release |
| Terminal nodes | finish, publish-public-release |
| Canonical checksum | `dd8469bdc476b42d244c198b6b8021eaf406bebcfc2d12be6884d6a5cc0c122d` |

## Flow

```mermaid
flowchart TD
    n_inspect[["Inspect\\n(operation / planned)"]]
    n_specify{"Specify\\n(decision / planned)"}
    n_implement["Implement\\n(work / planned)"]
    n_verify(["Verify\\n(verification / planned)"])
    n_finish["Finish\\n(work / planned)"]
    n_review_public_release(["Review public release\\n(verification / planned)"])
    n_approve_public_release{{"Authorize public repository\\n(human_gate / planned)"}}
    n_publish_public_release[["Publish and verify public repository\\n(operation / planned)"]]
    n_inspect -- "consumes" --> n_specify
    n_specify -- "consumes" --> n_implement
    n_implement -- "consumes" --> n_verify
    n_verify -- "consumes" --> n_finish
    n_verify -. "feedback <= 2" .-> n_implement
    n_review_public_release -- "consumes" --> n_approve_public_release
    n_review_public_release -- "consumes" --> n_publish_public_release
    n_approve_public_release -- "approves" --> n_publish_public_release
    n_approve_public_release -- "consumes" --> n_publish_public_release
```

## Nodes

| ID | Type | State | Executor | Goal | Outputs |
|---|---|---|---|---|---|
| `inspect` | `operation` | `planned` | agent: repository operator | Identify the verified RunPod profile and Git repository sharing workflow. | .development-graph/evidence/source-profile.json |
| `specify` | `decision` | `planned` | agent: repository operator | Bind both launchers and the settings guide to the same profile. | .development-graph/evidence/implementation-scope.json |
| `implement` | `work` | `planned` | agent: repository operator | Create the Windows and Linux launchers, shared profile, and settings guide. | runpod-endpoint.json, verified-manifest.json, weights.sha256, Deploy-RunPod.ps1, deploy-runpod.py, README.md, AGENTS.md, .gitignore, .gitattributes, author.md |
| `verify` | `verification` | `planned` | agent: repository operator | Verify the launchers, profile fidelity, and documented commands. | .development-graph/evidence/launcher-verification.json |
| `finish` | `work` | `planned` | agent: repository operator | Commit the verified portable repository locally. | .development-graph/evidence/repository-delivery.json |
| `review-public-release` | `verification` | `planned` | agent: release operator | Verify the clean, previously tested commit and its reviewed graph update contain only publishable repository files. | .development-graph/public-release/evidence/release-review.json |
| `approve-public-release` | `human_gate` | `planned` | human: repository owner | Record the repository owner's express authorization for the reviewed GitHub destination and commit. | .development-graph/public-release/evidence/publication-authority.json |
| `publish-public-release` | `operation` | `planned` | agent: release operator | Push the reviewed main commit to the authorized GitHub repository and verify its visibility and branch SHA without authentication. | .development-graph/public-release/evidence/github-publication.json |

## Edges

| ID | From | Type | To | Condition | Artifacts | Bound / exit |
|---|---|---|---|---|---|---|
| `inspect-to-specify` | `inspect` | `consumes` | `specify` | Upstream acceptance evidence is current and verified. | .development-graph/evidence/source-profile.json | — |
| `specify-to-implement` | `specify` | `consumes` | `implement` | Upstream acceptance evidence is current and verified. | .development-graph/evidence/implementation-scope.json | — |
| `implement-to-verify` | `implement` | `consumes` | `verify` | Upstream acceptance evidence is current and verified. | runpod-endpoint.json, verified-manifest.json, weights.sha256, Deploy-RunPod.ps1, deploy-runpod.py, README.md, AGENTS.md, .gitignore, .gitattributes, author.md | — |
| `verify-to-finish` | `verify` | `consumes` | `finish` | Upstream acceptance evidence is current and verified. | .development-graph/evidence/launcher-verification.json | — |
| `verify-feedback-to-implement` | `verify` | `feedback` | `implement` | Acceptance evidence identifies a correctable failure. | .development-graph/evidence/launcher-verification.json | max 2; Verification passes or two repair traversals exhaust and escalate to human review. |
| `review-to-public-approval` | `review-public-release` | `consumes` | `approve-public-release` | Reviewed evidence is current. | .development-graph/public-release/evidence/release-review.json | — |
| `review-to-publication` | `review-public-release` | `consumes` | `publish-public-release` | Reviewed evidence is current. | .development-graph/public-release/evidence/release-review.json | — |
| `public-approval-to-publication` | `approve-public-release` | `approves` | `publish-public-release` | Reviewed evidence is current. | .development-graph/public-release/evidence/publication-authority.json | — |
| `publication-approval-evidence` | `approve-public-release` | `consumes` | `publish-public-release` | Reviewed evidence is current. | .development-graph/public-release/evidence/publication-authority.json | — |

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
- Permissions: read [.development-graph/evidence/implementation-scope.json]; write [runpod-endpoint.json, verified-manifest.json, weights.sha256, Deploy-RunPod.ps1, deploy-runpod.py, README.md, AGENTS.md, .gitignore, .gitattributes, author.md]; external [—]; destructive `false`
- Execution: max `2` attempt(s), `30` minute(s); Every acceptance criterion has durable evidence.
- Side effects: `reversible` — Writes the declared files and local graph evidence.
- Rollback: Revert only files written by this node using the reviewed graph transaction or Git history.
- Approval required: `false`
- Acceptance:
  - `evidence-accepted` (artifact): Both launchers consume one JSON profile, preview by default, and create only when explicitly applied. The public documentation includes a portable author page. Evidence: `Deploy-RunPod.ps1, deploy-runpod.py, runpod-endpoint.json, and README.md Include author.md for attribution.`

### `verify` — Verify

- Goal: Verify the launchers, profile fidelity, and documented commands.
- Executor instructions: Verify the launchers, profile fidelity, and documented commands.
- Inputs: runpod-endpoint.json, verified-manifest.json, weights.sha256, Deploy-RunPod.ps1, deploy-runpod.py, README.md, AGENTS.md, .gitignore, .gitattributes, author.md
- Resources: —
- Permissions: read [runpod-endpoint.json, verified-manifest.json, weights.sha256, Deploy-RunPod.ps1, deploy-runpod.py, README.md, AGENTS.md, .gitignore, .gitattributes, author.md]; write [.development-graph/evidence/launcher-verification.json]; external [—]; destructive `false`
- Execution: max `2` attempt(s), `30` minute(s); Every acceptance criterion has durable evidence.
- Side effects: `reversible` — Writes the declared files and local graph evidence.
- Rollback: Revert only files written by this node using the reviewed graph transaction or Git history.
- Approval required: `false`
- Acceptance:
  - `evidence-accepted` (artifact): Both platforms produce matching payloads, reject invalid input, and send exactly one correctly scoped mocked create request on apply. Public links and attribution resolve without authentication. Evidence: `.development-graph/evidence/launcher-verification.json`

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

### `review-public-release` — Review public release

- Goal: Verify the clean, previously tested commit and its reviewed graph update contain only publishable repository files.
- Executor instructions: Verify the clean, previously tested commit and its reviewed graph update contain only publishable repository files.
- Inputs: external:verified-local-source
- Resources: —
- Permissions: read [external:verified-local-source]; write [.development-graph/public-release/evidence/release-review.json, .git/]; external [—]; destructive `false`
- Execution: max `2` attempt(s), `20` minute(s); Record checked evidence of the declared result.
- Side effects: `reversible` — Record release evidence locally.
- Rollback: Preserve the ledger and supersede only the local evidence with a corrected review.
- Approval required: `false`
- Acceptance:
  - `verified-result` (review): Verify the clean, previously tested commit and its reviewed graph update contain only publishable repository files. Evidence: `.development-graph/public-release/evidence/release-review.json`

### `approve-public-release` — Authorize public repository

- Goal: Record the repository owner's express authorization for the reviewed GitHub destination and commit.
- Executor instructions: Record the repository owner's express authorization for the reviewed GitHub destination and commit.
- Inputs: .development-graph/public-release/evidence/release-review.json
- Resources: —
- Permissions: read [.development-graph/public-release/evidence/release-review.json]; write [.development-graph/public-release/evidence/publication-authority.json]; external [—]; destructive `false`
- Execution: max `2` attempt(s), `20` minute(s); Record checked evidence of the declared result.
- Side effects: `reversible` — Record release evidence locally.
- Rollback: Preserve the ledger and supersede only the local evidence with a corrected review.
- Approval required: `false`
- Acceptance:
  - `verified-result` (policy): Record the repository owner's express authorization for the reviewed GitHub destination and commit. Evidence: `.development-graph/public-release/evidence/publication-authority.json`

### `publish-public-release` — Publish and verify public repository

- Goal: Push the reviewed main commit to the authorized GitHub repository and verify its visibility and branch SHA without authentication.
- Executor instructions: Push the reviewed main commit to the authorized GitHub repository and verify its visibility and branch SHA without authentication.
- Inputs: .development-graph/public-release/evidence/release-review.json, .development-graph/public-release/evidence/publication-authority.json
- Resources: public-github-release
- Permissions: read [.development-graph/public-release/evidence/release-review.json, .development-graph/public-release/evidence/publication-authority.json]; write [.git/, .development-graph/public-release/evidence/github-publication.json]; external [https://api.github.com, https://github.com]; destructive `true`
- Execution: max `2` attempt(s), `20` minute(s); Record checked evidence of the declared result.
- Side effects: `destructive` — Publish the reviewed commit to the authorized public GitHub repository and apply any website link explicitly included in the release scope.
- Rollback: Restrict repository visibility only under new owner authorization. Public copies can persist. A separately reviewed settings update can restore the previous repository website link.
- Approval required: `true`
- Acceptance:
  - `verified-result` (probe): Push the reviewed main commit to the authorized GitHub repository and verify its visibility and branch SHA without authentication. Verify any scoped repository website link in the same anonymous readback. Evidence: `.development-graph/public-release/evidence/github-publication.json`

## Assumptions

- None declared.

## Risks

- None declared.

## Provenance and validation

Project instructions: AGENTS.md

Canonical source: `development-graph.json`

Run these commands from the `graph-development` skill root after setting `PROJECT_ROOT` to this project's root:

```bash
: "${PROJECT_ROOT:?set PROJECT_ROOT to this project directory}"
python3 scripts/validate_graph.py "$PROJECT_ROOT/development-graph.json"
python3 scripts/render_graph.py "$PROJECT_ROOT/development-graph.json" --output "$PROJECT_ROOT/development-graph.md"
python3 scripts/validate_graph.py "$PROJECT_ROOT/development-graph.json" --markdown "$PROJECT_ROOT/development-graph.md"
```
