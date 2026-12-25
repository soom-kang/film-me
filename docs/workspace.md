# Workspace

**English** · [한국어](workspace.ko.md) · [Film Me](../README.md) · [Guide](README.md)

Keep originals, rebuildable files, film records and final deliveries separate. You work in chat. Workshop and the assigned sessions maintain these folders.

| Path | Contents and lifetime |
| --- | --- |
| `input/` | Read-only originals. You manage originals and backups |
| `cache/` | Files Workshop can make again |
| `work/film-flow/RUN_ID/` | One film's contract, requests, story and edits. Keep it for resumption |
| `output/film-flow/RUN_ID/` | Delivered files. Each output goes to a new path |
| `workshop/kit/`, `workshop/renderer/` | Distributed kit and the files for the offline VM |
| `workshop/materials/` | Local materials excluded from Git |

Git excludes footage, photos, transcripts and personal direction material. Cloning the repository does not bring them along.

## In a new film

- **Input.** Workshop reads only the files and folders you named and does not follow links that lead outside them. There is no registration step. The list of files is part of preparing the edit.
- **Assignments.** The Coordinator records each film's current step, worker, request, status, edit version, cuts in use and output. One writer works on an assigned edit at a time.
- **Late results.** A request remembers the source and edit versions it used. If they no longer match, its result is not applied. An uncertain request is held and never sent twice.
- **Finished work.** Pilots, previews, edits and delivered files are never overwritten. After a failed render, work resumes from the part that failed.

A new Run has no mode, boundary record or grants. Its `packets/` folder holds notes from assigned workers, never released copies. See [what a new Run does](architecture.md#inside-a-new-run).

## Protect the sources

Never move, rename or modify an original. If a file used in the edit is found to have changed, only the cuts that used it lose their frame times, effects, cached files, outputs and later decisions. Old blur positions are never applied to new content. You see the affected Pilot or preview again. Unrelated scenes stay.

The check compares file metadata. A replacement with identical metadata may go unnoticed.

## Resume a Run

| You say | What happens |
| --- | --- |
| “Carry on” | The film continues with its original owner, workspace, version and contract |
| “Make it again from the same footage” | A new Run under a new ID, once the earlier request is finished or cancelled |

A new Run takes only the source paths and direction notes. Earlier decisions, transfer permissions, frozen edits and task status stay with the old one. An unfinished request for the same film is reconnected first. Another film that uses the same folder can run on its own.

Changing the version in `run.json` never upgrades a film. A damaged or unknown contract stops with an explanation. Runs older than contract 1.0 continue only in their original environment.

## Resume only: contracts 1.0–1.3

**The rest of this page applies only to Runs started before v1.4.0.** Contracts 1.0–1.2 have no `mode`. A 1.3 Run keeps its recorded Protected or Personal mode. Never create any of these records for a new film.

![Read-only sources, rebuildable caches, private Run records and Masters have different owners and lifetimes.](figures/workspace.svg)

[Full-size figure](figures/workspace.svg) · [HTML source](figures/workspace.html)

## Folder layout

*Contracts 1.0–1.3.*

```text
input/                          # Read-only originals
cache/filmvision/               # Locally built tracking tool
work/film-flow/RUN_ID/
├── brief.md
├── sources.json                # IDs and versions without source paths
├── moments.md
├── run.json
├── personal.json               # Personal proposal only
├── packets/                    # Released copies per recipient and Director catalog deliveries such as C0001/
├── receipts/
├── private/                    # User and local Workshop only
│   ├── boundary.json           # Protected and 1.2 only
│   ├── personal.json           # Personal start record only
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

## Personal workspace

*Contract 1.3 Runs already recorded as `mode: personal`.* Same-account processes may reach private files or other roles’ work. Network separation and blind review cannot be guaranteed. The mode cannot change.

The user runs [start, ingest and approve](../workshop/README.md#personal) in a terminal. Workshop records consent in `private/personal.json`. The Coordinator writes only the proposal in `work/film-flow/RUN_ID/personal.json`, with IDs instead of paths. Never copy either file over the other or create `boundary.json`. The Coordinator may invoke approved local operations and bind verified Orca sessions to approved slots. Each slot names its packet. After approval 1, bind the selected session to a separate Director slot for the revision. Never broaden the Pilot assignment.

Check `guard status` before resuming or changing roles. Recheck versions, owner, consent, actual session, model, purpose, slot and revocations. Withdraw affected approvals before replacement. Approval 3 or `personal stop` closes production and sharing. Status and withdrawal remain available. Keep prior records and deliveries. Copies already sent may persist.

<a name="실작-허용-기록"></a>

## Boundary record

*Contract 1.2 and 1.3 Protected Runs only.* Actual isolation is checked for each role, and the user records the settings and consent in `private/boundary.json`. Recheck both before resuming. Even `ingest` cannot start without that record and all required permissions. Runs under v1.0.0 and v1.1.0 retain their original requirements.

The record attests to existing isolation. Workshop cannot establish the truth of the entries. **Whether Orca can enforce this separation remains unconfirmed.** Neither `--worktree current` nor user consent alone justifies `allowed`.

### Create the record

1. `run.json` already holds the fields of the [protection contract](../workshop/README.md#protection-contract). A 1.3 Protected Run has `skill_version` `1.3.0`, `workflow` `v7`, `workshop_contract` `1.3`, `engine` `5` and `mode` `protected`. A 1.2 Run retains `1.2.0`, `1.2` and no `mode`. Leave them unchanged.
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
  "workshop_contract": "1.3",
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
| At first open, record missing or any check other than `allowed` | All Run commands |
| Record lost or a check fails after opening | All but the limited actions below, including a stop on registration, observation, grants, releases, delivery, graphics, catalog, preview and Master |
| Missing owner or mismatch with Coordinator or sealed owner | All commands initially. Only the limited actions below remain after opening |
| Contract differs from `contract.json` or the sealed mode or version changes | All Run commands |
| Contract 1.2 added to a 1.1 private directory | All commands. Start a new Run |

If isolation fails or becomes uncertain, mark the entry `denied` or `unknown` and stop that role. Recover delivered copies first. Once the contract has been established, these limited protective and status actions remain available during a boundary failure.

- `guard hold`, `guard mute`, `guard box`, `guard circle`, `guard revoke`, `guard exposure` and `guard status`.
- `guard lift` only when adding protection. Relaxing protection requires the record again.
- `gfx status`, `gfx revoke` and `catalog withdraw`.
- `catalog retire` and `catalog revoke` only when you enter the exact `ID@VERSION` in your terminal. These actions are irreversible across Runs.

Other commands read the record at each start and preserve existing files. Check actual isolation before sharing anything with a new role. Workshop writes `contract.json` once to seal the contract and original owner. Never change or delete it to reconcile a mismatch.

### Relay requests

Under Protected, model sessions never run Workshop directly. They request work by ID. The Coordinator relays only assigned actions and returns IDs, status and sanitized errors. The user supplies the [two approval hashes](../workshop/README.md#approval-and-output) separately. There is no automatic relay.

For [graphics](../workshop/README.md#graphics), the Director writes `requests/q07.json` once under the assigned edit directory. The Coordinator passes only revision and request ID. You run `gfx export` and `gfx accept` from your terminal. The Director receives a job ID such as `j01` and `ready`, `held`, `failed` or `unknown`. See [job states](../workshop/README.md#new-artwork).

### Render VM boundary

Only an offline disposable VM with no network device may run the Director's code. Personally transfer only the corresponding bundle, for example `private/graphics/j01/bundle`. Never attach footage, protected copies, transcripts, `edit.json`, host home or sockets. If using mounts, attach the bundle read-only and a single empty writable output folder. Bring back only `output.mov` and `receipt.json`.

The worker stops on a missing VM marker, a network connection or an administrator account. These safeguards cannot enforce isolation. Without a [VM](../workshop/renderer/README.md), omit optional graphics or stop and report a required effect.

## Permissions and retention

*Contracts 1.0–1.3.*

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

No model, including the Coordinator, may open originals, caches or private files. Protected requires enforcement before access. Personal relies on adherence to these rules. Folder conventions and instructions alone cannot enforce isolation. See [write permissions](../AGENTS.md).

`sources.json` is an ID list. `private/paths.json` is authoritative for paths, hashes and timelines. If only the list is missing, the next command restores it. If the private record is lost or the files disagree, stop registration and production and restore from backup. Preserve IDs.

Run caches stay separate. Frozen revisions retain their own copies of graphics, composition data and fonts. Clearing `private/cache/` requires regenerating observation copies and excerpts. Rebuilding `cache/filmvision/` can prevent Master output for an existing frozen revision. Only you decide on deletion. A v1.0.0 Run keeps `cache/RUN_ID/` and stores previews and frozen records inside `pilot/` and `revisions/`.

## Restore a changed source

*Contracts 1.0–1.3.* If an approved source changes or disappears, hold output and restore the exact version. If that fails, follow these steps.

1. Preserve the record and register a new source version.
2. Repeat masking, human review and orientation.
3. Rebuild and release protected copies.
4. Rework notes, cuts and joins in a new revision.
5. Watch the whole revision and decide on approval 2 again.

## Steps for an older Run

*Contracts 1.0–1.3.*

1. The original Coordinator verifies permissions, actual settings, versions and workspace. Preserve `run`, versions, `owner` and the required 1.3 `mode`. Keep 1.0–1.2 unchanged. Recheck isolation and the applicable [boundary record](#boundary-record) for Protected or follow [Personal](#personal-workspace).
2. Compare `run.json` with the actual Orca Task or Dispatch.
3. Identify the last state and reason for stopping.
4. Confirm that the previous writer is no longer active.
5. Inspect completed work and resume at the first unfinished step.

Stop if ownership or writer status is uncertain. A lost Director session needs your approval for a replacement, scope and handoff. Withdraw prior access before rebuilding packet, grant and release. If continuity is uncertain or Orca reports `started_fresh`, stop without sending material.

For interrupted output see [delivery](delivery.md). For the order of files see [workflow](workflow.md).
