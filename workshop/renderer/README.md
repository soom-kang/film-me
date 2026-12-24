# Isolated graphics renderer

**English** · [한국어](README.ko.md) · [Film Me](../../README.md) · [Guide](../../docs/README.md)

Turn one Director-authored graphic into a silent transparent clip in a disposable offline VM. Use this worker only for Runs under contract 1.2 or 1.3.

![The user moves a frozen bundle to the offline VM. Only the transparent clip and receipt come back.](../../docs/figures/render.svg)

[Full-size figure](../../docs/figures/render.svg) · [HTML source](../../docs/figures/render.html)

**The host has no command to execute Director code.** Host Workshop prepares the bundle and receives the clip. You move both by hand. Without a VM omit optional artwork. Stop and report a missing required effect. Never create `/etc/film-me-renderer` on the host.

> This version has yet to run in a real VM. Installation, alpha, Korean type, HyperFrames PNG options and timing remain unconfirmed.

## Render one job

Start with an authorized [graphics request](../README.md#graphics). Steps 1 and 3 require your confirmation in the host terminal. Replace `RUN_ID` and use the job ID reported by export. Request `q07` and job `j01` are independent examples.

**1. Export on the host.** For a named Director's Pilot use `--candidate` in place of `--rev`.

```bash
.venv/bin/python -m workshop gfx export --run RUN_ID --rev r01 --request q07
```

Transfer only `private/graphics/j01/bundle/` into the VM, read-only. Files are owner-readable only. Make the VM render account the owner there.

**2. Render in the VM.** Use an empty output folder outside the input folder.

```bash
node /opt/film-me-renderer/worker.mjs \
  --input /mnt/bundle --output /home/render/out \
  --browser /opt/chrome-headless-shell/chrome-headless-shell --ffmpeg /usr/bin/ffmpeg
```

An example response is `{"id":"j01","state":"rendered","frames":75}`. Only the VM step is complete at `rendered`.

**3. Accept on the host.** Bring back only `output.mov` and `receipt.json`. Place them in `private/graphics/j01/return/`. Start acceptance, watch the entire drawing against black and white and confirm.

```bash
.venv/bin/python -m workshop gfx accept --run RUN_ID --id j01
```

The host rereads the authoring packet, Director in `run.json`, role, model and session in `private/boundary.json` and permissions for media and materials. Any change during viewing blocks acceptance. Only the host marks a usable graphic `ready`.

**4. Discard the VM.** Start the next graphic from a fresh image.

Inspect `gfx status --run RUN_ID [--id j01]`. To withdraw, use `gfx revoke --run RUN_ID --id j01 --reason REASON`. Renaming or renumbering a revoked graphic cannot bring it back. A withdrawn packet or changed Director or boundary can turn a previously accepted job into `held` even if it used no materials. See [job states](../README.md#new-artwork).

## Worker options

| Option | Value |
| --- | --- |
| `--input` | Required bundle directory |
| `--output` | Required empty directory |
| `--browser` | Required absolute path to chrome-headless-shell |
| `--ffmpeg` | Required absolute path to FFmpeg with `prores_ks` |
| `--hyperframes` | Absolute path to the installed HyperFrames package, required for that engine |
| `--font` | Korean font file. Defaults below |
| `--work` | Parent for temporary work. Defaults to system temp |
| `--minutes` | Overall limit from 1 to 240, default 20 |

## Prepare the VM

Download only while preparing the image, without a job, source media or host folders. Remove the network device before saving the image.

1. Install Node.js 20 or later, FFmpeg, chrome-headless-shell and `/bin/ps`. Debian provides `ps` in `procps`.
2. Copy this directory's unchanged `package.json`, `package-lock.json`, `*.mjs` and `*.tsx` to `/opt/film-me-renderer/`. Leave host `node_modules` behind. Inside that guest directory run

```bash
npm ci --ignore-scripts --no-audit --no-fund
```

Avoid `npm install` in the VM because it may change the lockfile. The worker stops on any missing or changed lockfile. A missing host lockfile blocks `gfx export`.

3. If needed, install HyperFrames **0.10.58** separately in another directory. Other versions are rejected.
4. Install a system-wide Korean font. The temporary home hides per-user fonts.

| Guest | Font | Default path |
| --- | --- | --- |
| macOS | Apple SD Gothic Neo | `/System/Library/Fonts/AppleSDGothicNeo.ttc` |
| Linux | Noto Sans CJK KR | `/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc` |

Host Workshop uses Apple SD Gothic Neo for captions and places. Guest Linux lettering will look different.

5. As administrator create the empty marker `/etc/film-me-renderer` **in the guest only**. Create a separate unprivileged worker account.
6. Remove network devices, shared clipboard and host sockets. If mounting anything, expose the bundle read-only and a single empty writable output folder. Set disk and memory limits in VM settings.

Check rights separately for Remotion, HyperFrames, browser and fonts, including applicable commercial terms. Rebuild the image when `workshop/renderer` changes. The worker rejects a renderer differing from the bundle.

## Bundle and receipt

The worker ignores dotfiles and rejects unexpected visible files.

| File | Contents |
| --- | --- |
| `job.json` | `id`, `engine`, `size`, `frames`, `fps`, `seed`, `props`, `renderer`, `bundle_digest` |
| `index.tsx` or `index.html` | One source file |
| `kit/` | Only for kit use. Remotion includes all `.ts` and `.tsx` files. HyperFrames includes `film.css` |

`receipt.json` contains exactly `id`, `engine`, `bundle_digest`, `input_digest`, `runtime` and `sha256`.

- Hash each file's bytes with SHA-256. Order by name and hash the combined lines of `hash  name` with SHA-256.
- `bundle_digest` covers source and kit. The worker compares its own result with `job.json`.
- `input_digest` adds `job.json` and describes the bytes actually read. A mismatch with the recorded host value prevents acceptance.
- `renderer` covers `package.json`, `package-lock.json`, `*.mjs` and `*.tsx` the same way. It excludes `node_modules`. The lockfile fixes the install and the worker separately checks direct package versions.
- `runtime` records engine and Node.js versions and the first 16 characters of the browser, FFmpeg and font file hashes.

The receipt catches mixed-up jobs or changed files in transit. It has no signature. A compromised VM can fabricate it.

## Accepted source

- TSX may import only `./kit`, `react` and `remotion`. Default-export one component receiving `frame`, `fps`, `width`, `height`, `durationFrames`, `seed` and `props`.
- HTML is a fragment with CSS motion. `window.film` supplies `frames`, `fps`, `width`, `height`, `seed` and `props`.
- A `kit-` class, `var(--ink)` or `var(--accent)` brings in `film.css`. Otherwise only the font is predefined.
- Use even dimensions from 16 up to 1920×1080, at most 900 frames at 30 fps, 256 KB of source and 16 KB of `props`.
- Exclude addresses, outside files, communication, wall-clock time and random values.
- Declare unchanged template source as `ID@VERSION` in `materials`. Missing declarations block new requests.
- Property types matter. Changing `true` to `1` requires a new request.

Kit versions are recorded even without a manual declaration. Revoking a kit blocks dependent graphics. Retirement only blocks new requests. Independent graphics remain unaffected.

## If rendering stops

On timeout, interruption or failure, the worker terminates bundler, browser and descendants before removing temporary files. If it cannot confirm termination, it keeps temporary files and produces no result. Shut down and discard the VM. Do the same after forcibly terminating the worker because the browser may remain active.

Never use `output.mov` without `receipt.json`.
