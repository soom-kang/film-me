# Resuming an earlier contract

**English** · [한국어](legacy.ko.md) · [Film Me](../README.md) · [Explore the guides](README.md) · 1.5.7

Read the original version and owner from `run.json` before opening media. Keep the original installation, sessions and workspace. Never rewrite `mode` or the contract number to open an existing film under a new version.

## Resume Decisions by Recorded Contract

| Version and contract | Mode | Isolation and scope | Action |
| --- | --- | --- | --- |
| `1.5.0`, `1.5.1`, `1.5.2`, `1.5.3`, `1.5.4`, `1.5.5`, `1.5.6` or `1.5.7` (`v8`, `1.5`, engine `7`) | None | Keep the owner, Brief, sound selection, Pilot pair, selected Director and decisions | [Restore the original v8 installation](recovery.md) and resume that revision |
| `1.4.0` or `1.4.1` (`v7`, `1.4`, engine `6`) | None | Keep 30 fps, original Pilot rules and the single output path | Use the [1.4 contract](../workshop/README.md#version-14) on the original installation |
| `1.3.0` (`v7`, `1.3`, engine `5`) | Keep `protected` or `personal` | `protected` enforces isolation and boundary record, `personal` stays inside approved allowlists and slots | Resume with `1.3.0`, edit contract `"1.3"`, earlier Workshop rules |
| `1.2.0` (`v7`, `1.2`, engine `5`) | Omit `mode` and Personal | Enforced isolation, boundary record, `"1.2"` in `boundary.json` and `edit.json` | Resume with `1.2.0` and packet rules |
| `1.1.0` (`v7`, `1.1`, engine `4`) | Omit `mode` and Personal | Enforced isolation, no `boundary.json` or `contract.json`, no `gfx`, `catalog`, `graphics`, `composites`, overlays, or `id`/`style_ref` | Resume with `1.1.0`, edit `"1.1"`, keep registered PNG and MOV |
| `1.0.0` (engine `"3"`) | Omit `mode` and `private/` | Legacy commands only, no `--faces hidden` or tracked masking, 1920x1080 `30000/1001`, legacy `music` only | Resume on `1.0.0` only without protection needs |
| Workflows `v3`–`v6` | Original | Original environment required | Resume only in original environment |

## Shared Resume Boundaries (1.0 to 1.3)

Never convert `protected` to `personal` or revive permissions closed by revocation, abort, or approval 3. Across `1.1` to `1.3`, local work never authorizes transfers, so Workshop puts separately approved copies in local packets only. Sessions open only released copies, never `input/`, `cache/`, `private/`, or original paths, and models never touch the boundary record. Only the user runs user-only commands, VM transfers, and releases of hand-drawn results after full playback. Switching a model or session stops that role, revokes its packet, and rebuilds affected outputs.

## Example Resume Path

A protected 1.3 Run needs its original isolation and permission records. If the user requests a remake, wait for the previous request to finish or be cancelled. In the v8 environment use a new ID, `start --workflow v8 --restart OLD` and explicit allowed paths. Carry over no edit, approvals or transfer permissions.

## When to Stop and Next Step

Stop without opening media if isolation is uncertain, mixed contract files appear (like `boundary.json` or `contract.json` in `1.1`), `sources.json` mismatches local records, or permission or revocation state is unclear. On exposure, halt sharing, approval, and publication, note that sent material cannot be guaranteed recoverable, and follow revocation steps. Never hand-edit `sources.json` or reuse `q` numbers. Next, inspect `run.json` first, then resume under the recorded contract's Workshop resume-only rules or confirm a fresh `--restart` Run in chat.

## Keep reading

[Resume or restart](https://github.com/soom-kang/film-flow/blob/v1.5.7/docs/recovery.md) · [Workspace and records](workspace.md) · [Workshop CLI and edit.json](../workshop/README.md)
