# Resuming an earlier contract

**English** · [한국어](legacy.ko.md) · [Film Me](../README.md) · [Explore the guides](README.md) · v1.4.1

Resume with the original Skill version, owner and workspace. Read `run.json` before opening media. Never change its version, `mode` or `owner` to upgrade a film. Contracts 1.0–1.3 apply only to existing Runs. New 1.4.1 films have no `mode`.

![Decision matrix routing recorded skill versions and contracts 1.0 to 1.4.0 to their resume rules or a fresh restart.](figures/legacy.svg)

[Full size](figures/legacy.svg) · [HTML source](figures/legacy.html)

## Resume Decisions by Recorded Contract

| Version and contract | Mode | Isolation and scope | Action |
| --- | --- | --- | --- |
| `1.4.0` (`v7`, `1.4`) | None | Keeps `1.4.0` owner, workspace, and state | Resume on `1.4.0`, keep `run.json` intact |
| `1.3.0` (`v7`, `1.3`, engine `5`) | Keep `protected` or `personal` | `protected` enforces isolation and boundary record, `personal` stays inside approved allowlists and slots | Resume with `1.3.0`, edit contract `"1.3"`, earlier Workshop rules |
| `1.2.0` (`v7`, `1.2`, engine `5`) | Omit `mode` and Personal | Enforced isolation, boundary record, `"1.2"` in `boundary.json` and `edit.json` | Resume with `1.2.0` and packet rules |
| `1.1.0` (`v7`, `1.1`, engine `4`) | Omit `mode` and Personal | Enforced isolation, no `boundary.json` or `contract.json`, no `gfx`, `catalog`, `graphics`, `composites`, overlays, or `id`/`style_ref` | Resume with `1.1.0`, edit `"1.1"`, keep registered PNG and MOV |
| `1.0.0` (engine `"3"`) | Omit `mode` and `private/` | Legacy commands only, no `--faces hidden` or tracked masking, 1920x1080 `30000/1001`, legacy `music` only | Resume on `1.0.0` only without protection needs |
| Workflows `v3`–`v6` | Original | Original environment required | Resume only in original environment |

## Shared Resume Boundaries (1.0 to 1.3)

Never convert `protected` to `personal` or revive permissions closed by revocation, abort, or approval 3. Across `1.1` to `1.3`, local work never authorizes transfers, so Workshop puts separately approved copies in local packets only. Sessions open only released copies, never `input/`, `cache/`, `private/`, or original paths, and models never touch the boundary record. Only the user runs user-only commands, VM transfers, and releases of hand-drawn results after full playback. Switching a model or session stops that role, revokes its packet, and rebuilds affected outputs.

## Example Resume Path

Suppose `run.json` lists `1.3.0`, `v7`, `1.3`, engine `5`, and `protected` for the original owner. To finish that revision, the operator verifies tool-enforced isolation and the boundary record, then follows Workshop's resume-only rules for `1.3`. If the user asks in chat to remake the film on `1.4.1`, check open tasks and outputs, leave the `1.3.0` Run intact, and start a new Run ID with `--restart`, copying only source paths and brief notes without prior edits, approvals, or permissions.

## When to Stop and Next Step

Stop without opening media if isolation is uncertain, mixed contract files appear (like `boundary.json` or `contract.json` in `1.1`), `sources.json` mismatches local records, or permission or revocation state is unclear. On exposure, halt sharing, approval, and publication, note that sent material cannot be guaranteed recoverable, and follow revocation steps. Never hand-edit `sources.json` or reuse `q` numbers. Next, inspect `run.json` first, then resume under the recorded contract's Workshop resume-only rules or confirm a fresh `--restart` Run in chat.

## Keep reading

[Resume or restart](https://github.com/soom-kang/film-flow/blob/main/docs/recovery.md) · [Workspace and records](workspace.md) · [Workshop CLI and edit.json](../workshop/README.md)
