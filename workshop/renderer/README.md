# Render one graphic in an offline VM

**English** · [한국어](README.ko.md) · [Film Me](../../README.md) · [Explore the guides](../../docs/README.md) · Workshop 1.5

Send only the exported read-only `bundle` folder to a disposable offline VM to render one silent transparent ProRes 4444 `output.mov` and `receipt.json`. Host Workshop never runs Director code, and never create `/etc/film-me-renderer` on the host. Live VM alpha, Korean font, PNG, and timing remain unconfirmed.

[Host commands and round trip](#host-commands-and-round-trip) · [Bundle contents and source rules](#bundle-contents-and-source-rules) · [Worker options and VM setup](#worker-options-and-vm-setup) · [Return contract and failure states](#return-contract-and-failure-states)

![Host Workshop exports a read-only bundle to an offline VM and accepts only the returned clip and receipt.](../../docs/figures/render.svg)

[Full size](../../docs/figures/render.svg) · [HTML source](../../docs/figures/render.html)

<a id="render-one-job"></a>

## Host commands and round trip

Contracts `1.4` and `1.5` export and accept full-film graphics directly without `--packet`.

From the Film Me root, `workshop` means `.venv/bin/python -m workshop`. Replace `RUN_ID` with the active Run. The request number `q07` and job number `j01` are independent examples.

```bash
workshop gfx export --run RUN_ID --rev r01 --request q07
```

1. Read `job_id` from the host reply. If `state` is `held` and `code` is `render`, use the returned `bundle` and `return` paths, relative to the project root. A `ready` job needs no new render. Stop on `failed` or `unknown`.
2. For `job_id` `j01`, copy only `work/film-flow/RUN_ID/private/graphics/j01/bundle/` to the VM as read-only input. Run the worker below with a separate empty output directory. The worker's `{"id":"j01","state":"rendered","frames":75}` means only that rendering finished in the VM.
3. Bring only `output.mov` and `receipt.json` back into `work/film-flow/RUN_ID/private/graphics/j01/return/` on the host. Use the same returned `job_id` for `--id`. A changed drawing needs a fresh request number.

```bash
workshop gfx accept --run RUN_ID --id j01
```

Check for `ready` before using the clip. Discard the VM after the job.

**Resume only** (`1.2`–`1.3`) runs `.venv/bin/python -m workshop gfx export` (`--candidate` for Pilots), `accept` with black-and-white terminal review, `gfx status`, and `gfx revoke --reason REASON`, re-checking packets, `run.json`, and `private/boundary.json`.

<a id="accepted-source"></a>

## Bundle contents and source rules

The worker ignores dotfiles and rejects extra files. Bundle `job.json` (`id`, `engine`, `size`, `frames`, `fps`, `seed`, `props`, `renderer`, `bundle_digest`), `index.tsx` or `index.html`, and optional `kit/` (`.ts`/`.tsx` or `film.css`).

- Remotion (`index.tsx`) imports `./kit`, `react`, `remotion` only and default-exports a component taking `frame`, `fps`, `width`, `height`, `durationFrames`, `seed`, `props`.
- HyperFrames (`index.html`) uses CSS motion with `window.film`, loading `film.css` via `kit-`, `var(--ink)`, or `var(--accent)`.
- Limits are even `16`–`1920x1080`, `900` frames, `256 KB` source, `16 KB` `props` (strict types). Use the job's `25` fps for contract 1.5 full edits and `30` fps for earlier contracts. Contract 1.5 Pilots and combination cuts use [built-in effects](../EFFECTS.md). Ban URLs, external files, network, clocks, randomness, and list templates as `ID@VERSION` in `materials`.

<a id="worker-options"></a>
<a id="prepare-the-vm"></a>

## Worker options and VM setup

```bash
node /opt/film-me-renderer/worker.mjs \
  --input /mnt/bundle --output /home/render/out \
  --browser /opt/chrome-headless-shell/chrome-headless-shell --ffmpeg /usr/bin/ffmpeg
```

| Option | Value |
| --- | --- |
| `--input`, `--output` | Required bundle and empty output folders |
| `--browser`, `--ffmpeg` | Absolute paths to `chrome-headless-shell` and FFmpeg (`prores_ks`) |
| `--hyperframes` | Absolute path to HyperFrames `0.10.58` |
| `--font` | Korean font (`/System/Library/Fonts/AppleSDGothicNeo.ttc` on macOS, `/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc` on Linux) |
| `--work`, `--minutes` | Temp parent and `1`–`240` timeout (default `20`) |

Prepare the guest online with no jobs or host mounts. Install Node.js `20+`, FFmpeg, `chrome-headless-shell`, `/bin/ps` (`procps`), system Korean fonts (Linux Noto Sans CJK KR differs from Apple SD Gothic Neo), and HyperFrames `0.10.58`. Copy `package.json`, `package-lock.json`, `*.mjs`, `*.tsx` to `/opt/film-me-renderer/` without `node_modules` and run `npm ci --ignore-scripts --no-audit --no-fund` (never `npm install`). Create guest-only `/etc/film-me-renderer` and an unprivileged worker, remove network, clipboard, and sockets, cap disk and memory, and rebuild on `workshop/renderer` changes.

### Updating the VM after the security patch

The override replaces only Remotion `4.0.550`'s pin of `semver@7.5.3` with `7.8.6`, which fixes the [range parsing vulnerability](https://github.com/advisories/GHSA-rfgr-cjwv-66j6). When upgrading Remotion, remove the override once the dependency tree resolves to patched versions on its own.

Both npm files contribute to the renderer digest. Rebuild the VM image from the same commit as the host before processing new bundles with **either Remotion or HyperFrames**. Keep accepted graphics. Do not send pending older bundles to the new VM. For contracts 1.4 and 1.5, confirm no render is active, then export pending work under a fresh request ID. The original ID still refers to the previous job.

<a id="bundle-and-receipt"></a>
<a id="if-rendering-stops"></a>

## Return contract and failure states

`receipt.json` holds `id`, `engine`, `bundle_digest`, `input_digest`, `runtime`, `sha256`. SHA-256 digests hash sorted `hash  name` lines (`bundle_digest` for source and `kit/`, `input_digest` plus `job.json`, `renderer` for renderer files and lockfile). `runtime` logs versions and 16-character tool and font hashes. Receipts have no signature.

Stop and discard the VM on extra files, lockfile or digest mismatches, wrong HyperFrames versions, timeouts, or kills. Never use `output.mov` without `receipt.json`. On failure, the worker kills bundler, browser, and child processes before cleanup, keeping temp files with no output if unconfirmed. Without a VM, omit optional art and ask in chat about required effects.

## Keep reading

[Graphics and compositing](../../docs/graphics.md) · [Recovering a local job](../../docs/recovery.md) · [Workshop CLI and edit.json](../README.md)
