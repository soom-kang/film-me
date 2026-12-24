# Workspace

**English** · [한국어](workspace.ko.md) · [Film Me](../README.md) · [Guide](README.md)

Keep originals, rebuildable files, film records and final deliveries separate.

![Read-only sources, rebuildable caches, private Run records and Masters have different owners and lifetimes.](figures/workspace.svg)

[Full-size figure](figures/workspace.svg) · [HTML source](figures/workspace.html)

## Folder layout

```text
input/                          # Read-only originals
cache/filmvision/               # Locally built tracking tool
work/film-flow/RUN_ID/
├── brief.md
├── sources.json                # IDs and versions without source paths
├── moments.md
├── run.json
├── packets/                    # Released copies per recipient and Director catalog deliveries such as C0001/
├── receipts/
├── private/                    # User and local Workshop only
│   ├── boundary.json           # User-written boundary record
│   ├── contract.json           # Contract sealed by Workshop
│   ├── paths.json
│   ├── guard.json
│   ├── analysis/
│   ├── graphics/j01/           # Graphic job, VM bundle and result
│   ├── catalog/ledger.json     # Catalog delivery log
│   ├── renders/
│   │   ├── pilot/CANDIDATE/    # Pilot result and frozen inputs like those below
│   │   └── revisions/r01/
│   │       ├── preview.mp4
│   │       ├── edit.snapshot.json
│   │       ├── timeline.json
│   │       ├── frames.jsonl
│   │       ├── frozen/
│   │       └── binding.json
│   ├── neutral/PACKET/         # Anonymous Pilot copies
│   └── cache/                  # Observation copies and excerpts
├── pilot/CANDIDATE/            # Assigned author's edit inputs
│   ├── story.md
│   ├── edit.json
│   ├── gfx/lamp/index.tsx      # Named Director's artwork
│   └── requests/q01.json       # Single-use request ID
└── revisions/r01/              # Edit inputs and first impressions
    ├── story.md
    ├── edit.json
    ├── gfx/
    ├── requests/
    └── audience.md
output/film-flow/RUN_ID/r01/a01/
└── master.mp4
workshop/kit/                   # Distributed kit and adaptable examples
workshop/renderer/              # Renderer files for the offline VM
workshop/materials/             # Local materials excluded from Git
└── kept/                       # Pinned versions, templates, drafts, retirements and revocations
```

`r01` identifies the first edit revision. Extending the pause on the pier changes the revision. A new output attempt for exactly the same edit changes `a01` instead.

<a name="실작-허용-기록"></a>

## Boundary record

Before creating a Run, confirm that isolation works. After creation, the user records the actual settings and consent in `private/boundary.json`. For v1.2.0 even `ingest` cannot start without that record and all required permissions. Runs under v1.0.0 and v1.1.0 retain their original requirements.

The record attests to existing isolation. Workshop cannot establish the truth of the entries. **Whether Orca can enforce this separation remains unconfirmed.** Neither `--worktree current` nor user consent alone justifies `allowed`.

### Create the record

1. The Coordinator creates `run.json` under the [protection contract](../workshop/README.md#protection-contract) with `skill_version` `1.2.0`, `workflow` `v7`, `workshop_contract` `1.2` and `engine` `5`.
2. Recheck actual mounts, permissions, network policy and session continuity with the operator.
3. In your own terminal create the directory and write the file yourself. Models must never read or write it. Replace `jeju`, session details, decision IDs and timestamps with the actual values.

```bash
mkdir -m 700 work/film-flow/jeju/private
# Write work/film-flow/jeju/private/boundary.json in your editor before continuing
chmod 600 work/film-flow/jeju/private/boundary.json
```

```json
{
  "run": "jeju",
  "workshop_contract": "1.2",
  "checks": {
    "permission": { "state": "allowed", "basis": "DECISION-01", "at": "2026-12-24T10:00:00+09:00" },
    "workshop":   { "state": "allowed", "basis": "HOST-POLICY-01", "at": "2026-12-24T10:05:00+09:00" },
    "tools":      { "state": "allowed", "basis": "BRIEF-TOOLS-01", "at": "2026-12-24T10:06:00+09:00" }
  },
  "roles": [
    {
      "role": "coordinator", "model": "actual model and effort", "session": "SESSION_ID",
      "checks": {
        "files":      { "state": "allowed", "basis": "VM-A-MOUNT-01", "at": "2026-12-24T10:10:00+09:00" },
        "network":    { "state": "allowed", "basis": "VM-A-NET-01", "at": "2026-12-24T10:12:00+09:00" },
        "continuity": { "state": "allowed", "basis": "VM-A-RESUME-01", "at": "2026-12-24T10:15:00+09:00" }
      }
    }
  ]
}
```

| Entry | When you can record `allowed` |
| --- | --- |
| `checks.permission` | You explicitly approved source handling, actual model and session for each role, purpose and scope of picture, sound and copies |
| `checks.workshop` | Local Workshop and any renderer block outbound transfers, host control sockets and shared services that could bypass controls |
| `checks.tools` | Required engines and usage rights are ready. Report missing optional effects to the Director. Stop on missing required features |
| `roles[].checks.files` | Inputs are read-only and only assigned outputs writable. Block `input/`, `cache/`, `private/`, other roles, host home and automatically loaded personal instructions |
| `roles[].checks.network` | Policy restricts connections to approved model services. Work tools cannot send material externally |
| `roles[].checks.continuity` | The requested model and effort can start and the same session can resume inside the boundary |

Use exactly these keys and one row per session. Exactly one `coordinator` must match `owner` in `run.json`. Only `allowed` passes. `denied`, `undecided` and `unknown` stop work. Keep `basis` to a decision or policy ID of at most 128 characters. Exclude paths, accounts, personal details and secrets. Use the actual time with a time zone in `at`. Future times fail. The user running Workshop must own the file and keep it private.

### Changing roles

Leave out roles until ready. Before `guard packet`, confirm isolation and add the new role. Personally match role, model and session to the packet before confirming it. For a model or session change, stop that role, withdraw the old packet and grants, then update the record. Recheck the boundary and refresh `at` before follow-up requests. Keep the Coordinator session fixed. If the original owner cannot resume, stop and ask.

When approval 1 promotes a candidate, **replace the single row for that session**.

1. Confirm continuity and isolation for the new files and directories.
2. Change `candidate` to `director`. Renew `checks` evidence and `at` while retaining `model` and `session`.
3. The Coordinator records that session as `director` in `run.json`. Arrange [a new packet](../workshop/README.md#renew-access-after-approval-1), grant, release and delivery for the film.

The updated row cannot start new work on the candidate packet. Never assign the film to the other candidate's row.

### Stop conditions

| Condition | Stop |
| --- | --- |
| At first open, record missing or any check other than `allowed` | All Workshop commands |
| Record lost or a check fails after opening | All but the limited actions below, including a stop on registration, observation, grants, releases, delivery, graphics, catalog, preview and Master |
| Missing owner or mismatch with Coordinator or sealed owner | All commands initially. Only the limited actions below remain after opening |
| Contract differs from `contract.json` or a 1.2 Run is relabeled 1.0 or 1.1 | All Workshop commands |
| Contract 1.2 added to a 1.1 private directory | All commands. Start a new Run |

If isolation fails or becomes uncertain, mark the entry `denied` or `unknown` and stop that role. Recover delivered copies first. Once the contract has been established, these limited protective and status actions remain available during a boundary failure.

- `guard hold`, `guard mute`, `guard box`, `guard circle`, `guard revoke`, `guard exposure` and `guard status`.
- `guard lift` only when adding protection. Relaxing protection requires the record again.
- `gfx status`, `gfx revoke` and `catalog withdraw`.
- `catalog retire` and `catalog revoke` only when you enter the exact `ID@VERSION` in your terminal. These actions are irreversible across Runs.

Other commands read the record at each start and preserve existing files. Check actual isolation before sharing anything with a new role. Workshop writes `contract.json` once to seal the contract and original owner. Never change or delete it to reconcile a mismatch.

### Relay requests

Model sessions never run Workshop directly. They request work by ID. The Coordinator relays only assigned actions and returns IDs, status and sanitized errors. The user supplies the [two approval hashes](../workshop/README.md#approval-and-output) separately. There is no automatic relay.

For [graphics](../workshop/README.md#graphics), the Director writes `requests/q07.json` once under the assigned edit directory. The Coordinator passes only revision and request ID. You run `gfx export` and `gfx accept` from your terminal. The Director receives a job ID such as `j01` and `ready`, `held`, `failed` or `unknown`. See [job states](../workshop/README.md#new-artwork).

### Render VM boundary

Only an offline disposable VM with no network device may run the Director's code. Personally transfer only the corresponding bundle, for example `private/graphics/j01/bundle`. Never attach footage, protected copies, transcripts, `edit.json`, host home or sockets. If using mounts, attach the bundle read-only and a single empty writable output folder. Bring back only `output.mov` and `receipt.json`.

The worker stops on a missing VM marker, a network connection or an administrator account. These safeguards cannot enforce isolation. Without a [VM](../workshop/renderer/README.md), omit optional graphics or stop and report a required effect.

## Permissions and retention

| Path | Access and lifetime |
| --- | --- |
| `input/` | Read-only. You manage originals and backups |
| `work/film-flow/RUN_ID/` | Assigned writers only. Preserve the history for resumption |
| `pilot/`, `revisions/` | Assigned sessions write edit inputs. Workshop reads them and stores results elsewhere. Retain each revision and leave `edit.json` untouched after preview |
| `private/` | You and Workshop only. Keep decisions, revocations and exposures. Only `private/cache/` can be rebuilt here |
| `private/renders/` | Workshop stores a whole revision and reads it at Master. Never overwrite. Release copies of `preview.mp4` and `timeline.json` only. Withhold `frames.jsonl` and `frozen/` |
| `private/graphics/` | VM bundles and accepted results. No model access. Give revised art a new ID and keep frozen copies separately |
| `packets/` | Released copies and selected materials for one recipient. Quarantine on revocation |
| `workshop/materials/kept/` | User-managed versions and templates across Runs. Create a new version for changes. Retirement and revocation are permanent |
| `output/film-flow/RUN_ID/` | Fresh paths only. Keep delivery and attempt records |

Block all model sessions, including the Coordinator, from originals, caches and private files. Stop before access if tools cannot enforce this. Folder conventions and instructions alone are insufficient. See [write permissions](../AGENTS.md).

`sources.json` is an ID list. `private/paths.json` is authoritative for paths, hashes and timelines. If only the list is missing, the next command restores it. If the private record is lost or the files disagree, stop registration and production and restore from backup. Preserve IDs.

Run caches stay separate. Frozen revisions retain their own copies of graphics, composition data and fonts. Clearing `private/cache/` requires regenerating observation copies and excerpts. Rebuilding `cache/filmvision/` can prevent Master output for an existing frozen revision. Only you decide on deletion. A v1.0.0 Run keeps `cache/RUN_ID/` and stores previews and frozen records inside `pilot/` and `revisions/`.

## Protect the sources

Never move, rename or modify an original. Make proxies, Pilots, previews and Masters elsewhere. If an approved source changes or disappears, hold output and restore the exact version. If that fails, follow these steps.

1. Preserve the record and register a new source version.
2. Repeat masking, human review and orientation.
3. Rebuild and release protected copies.
4. Rework notes, cuts and joins in a new revision.
5. Watch the whole revision and decide on approval 2 again.

Git excludes footage, photos, transcripts and personal direction material.

## Resume a Run

1. The original Coordinator confirms permissions, isolation, versions and workspace. The user personally revisits the [boundary record](#boundary-record) for v1.2.0. Keep older contracts unchanged. Preserve `run`, all four versions and `owner`. Update only `director`, `attempts` and `approvals` as work proceeds.
2. Compare `run.json` with the actual Orca Task or Dispatch.
3. Identify the last state and reason for stopping.
4. Confirm that the previous writer is no longer active.
5. Inspect completed work and resume at the first unfinished step.

Stop if ownership or writer status is uncertain. A lost Director session needs your approval for a replacement, scope and handoff. Withdraw prior access before rebuilding packet, grant and release. If continuity is uncertain or Orca reports `started_fresh`, stop without sending material.

For interrupted output see [delivery](delivery.md). For the order of files see [workflow](workflow.md).
