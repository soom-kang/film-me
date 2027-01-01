# Choosing among 27 project skills

**English** · [한국어](skills.ko.md) · [Film Me](../README.md) · [Explore the guides](README.md) · 1.7.0

[Skill index](../workshop/skill-index.json) 1.2.0 lists 27 entries. Use only guidance available in this workspace for the current stage and role. An index entry alone does not establish installation.

Skip procedures that generate validation or test code. The [project rules](../AGENTS.md) also cover temporary commands and delegated work.

[Reading the table](#reading-the-table) · [none](#engine-none-12-skills) · [workshop](#engine-workshop-5-skills) · [remotion](#engine-remotion-7-skills) · [hyperframes](#engine-hyperframes-3-skills) · [An example from a conversation](#an-example-from-a-conversation) · [When to leave a skill out](#when-to-leave-a-skill-out)

![Maps all 27 skills into none (12), remotion (7), workshop (5), and hyperframes (3) without duplicate entries.](figures/skills.svg)

[Full size](figures/skills.svg) · [HTML source](figures/skills.html)

<a id="what-a-clone-contains"></a>
<a id="from-a-guide-to-an-edit"></a>
<a id="send-a-guide-to-the-director"></a>
<a id="origins-and-rights"></a>
<a id="twenty-external-installations"></a>
<a id="seven-project-editions"></a>
<a id="earlier-sources-for-the-six-replacements"></a>

## Reading the table

In workflow `v8` under Workshop contract `1.7` and engine `7`, invoking a single project Skill inside a Run never delegates work to another agent, grants new permissions, or creates extra approval gates. The calling role applies the guidance directly inside its assigned scope. User chat requests differ from operator and Coordinator Run instructions. Skills marked on request run only when the user asks in chat, and any Skill used outside a Run answers in user chat and writes a new file outside `work/film-flow/` only when the user chooses a save location.

All 27 Skills appear once in index `1.2.0` with no duplicate registrations. If a nested guide shares a name, the top-level registered Skill governs. No Skill runs bundled scripts, auto-cuts footage, auto-transcribes, uploads, or publishes.

| Field | Values and meaning |
|---|---|
| `origin` | `lock` (20 Skills locked from upstream bases), `local` (7 Skills authored inside Film Me) |
| `modified` | `true` (6 `lock` Skills adapted locally for Film Me rules), `false` (21 unmodified Skills) |
| `use` | `Guide (가이드)` core craft guide, `Optional (선택)` situational aid, `On request (별도 요청)` explicit user chat request only, `Research (연구)` permitted reference study, `Reference (참고)` implementer lookup, `Priority 1 (P1)` primary graphic or caption path, `Priority 2 (P2)` secondary graphic or separation path |
| `engine` | `none` (12 judgment, planning, and text Skills), `workshop` (5 local Workshop settings Skills), `remotion` (7 isolated VM TSX graphic Skills), `hyperframes` (3 isolated VM HTML, CSS, and SVG Skills) |

<a id="all-27-skills"></a>

## Engine none (12 Skills)

These 12 Skills guide research, observation logs, dialogue planning, revision notes, and requested copy without calling a render engine. Taste notes and reference cards go only to the selected Director after approval 1, never to open-choice Pilot candidates.

| Skill | Origin, Mod, Use, Engine | Stage and role | Purpose and selection reason | Input to output | Skip condition and prohibition |
|---|---|---|---|---|---|
| [`taste-distillation`](../.agents/skills/taste-distillation/SKILL.md) | `local`, `false`, Guide (`가이드`), `none` | Pre-run, Story, Edit / Selected Director after approval 1 | Separates observed visual and sound facts from interpretation in reference clips so reusable principles carry explicit limits | Reference observations to paired use and avoid rules on separate fact and interpretation lines | Skip when no reference guides the film. Never collect new reference works |
| [`taste-application`](../.agents/skills/taste-application/SKILL.md) | `lock`, `false`, Guide (`가이드`), `none` | Edit, Polish / Selected Director after approval 1 | Tests whether one color or rhythm principle from a card solves a concrete cut problem | Target cut issue and card principle to side-by-side comparison favoring clearer expressions | Skip when the unapplied cut shows the face better or during open-choice Pilots. Never generate frames via external services |
| [`taste`](../.agents/skills/taste/SKILL.md) | `lock`, `false`, Optional (`선택`), `none` | Brief, Edit, Polish / Selected Director after approval 1 | Converts abstract mood words into inspectable light direction, contrast, and texture language | Desired visual feel to concrete light and texture notes | Skip when natural color matching suffices. Never force music-video genre or speed onto travel scenes |
| [`content-engine`](../.agents/skills/content-engine/SKILL.md) | `lock`, `false`, On request (`별도 요청`), `none` | Post-Review, Master, or outside a Run / Coordinator or Director | Drafts titles, descriptions, or short-clip plans strictly from moments present in the finished cut | Finished cut moments to draft title, description, or short-form plan text | Skip unless the user explicitly asks in chat. Never publish |
| [`reverse-any-video`](../.agents/skills/reverse-any-video/SKILL.md) | `lock`, `false`, Research (`연구`), `none` | Outside a Run / Researcher or Director with permission | Distills cut lengths, sound joins, and text hold durations from a permitted reference segment into cards | Permitted reference clip to principle cards paired with observed ranges | Skip during standard Runs because research is never a Run prerequisite. Never clone or download finished works |
| [`style-sampling`](../.agents/skills/style-sampling/SKILL.md) | `lock`, `false`, Optional (`선택`), `none` | Edit, Polish / Director | Chooses a brief visual style for short informational explanations inside a larger film | Explanatory segment to temporary style choice returning to surrounding conversation color and type | Skip when no explanatory styling is needed. Never apply one uniform style across an entire travel film |
| [`ffmpeg-skill`](../.agents/skills/ffmpeg-skill/SKILL.md) | `lock`, `false`, Reference (`참고`), `none` | Implementation / Workshop implementer | Looks up FFmpeg filter and parameter meanings while Directors describe desired results in plain language | Filter question to parameter meaning mapped to Workshop options | Skip during editing because Directors choose from Workshop values. Never run bundled scripts or use them for automated scoring |
| [`video-use`](../.agents/skills/video-use/SKILL.md) | `lock`, `false`, Guide (`가이드`), `none` | Story, Pilot, Edit / Director | Surfaces dialogue-level cut and graphic ideas by sorting each conversation block | Conversation block to one kept line, one kept expression, and one trimmed explanation | Skip when `moments.md` and `story.md` already settle the cut. Never transcribe separately or auto-delegate to other workers |
| [`openchatcut`](../.agents/skills/openchatcut/SKILL.md) | `local`, `false`, Optional (`선택`), `none` | Review, revision Edit / Coordinator or Director | Organizes scattered cut and caption feedback into one structured revision table | Review comments to one-line rows with edit timestamp, change, and reason for the next revision | Skip when no revision feedback exists. Never connect to external editing apps or services |
| [`watch`](../.agents/skills/watch/SKILL.md) | `local`, `false`, Guide (`가이드`), `none` | Discover, Edit, Polish / Coordinator, Scout, Close look, Director | Logs actually viewed frames, directly heard audio, and unobserved gaps separately for honest reporting | Observed samples and directly returned audio to separate visual, audio, and gap records | Skip labeling transcripts or still frames as viewing. Never pass `watch` logs to Pilot candidates or Audience |
| [`yt-chapters`](../.agents/skills/yt-chapters/SKILL.md) | `local`, `false`, On request (`별도 요청`), `none` | Post-Review, Master / Coordinator or Director | Drafts non-spoiler chapter timestamps and titles from an approved revision | Approved cut timestamps to draft chapter text without revealing the ending | Skip unless requested in user chat because default delivery is `master.mp4` only. Never publish or upload |
| [`yt-edit`](../.agents/skills/yt-edit/SKILL.md) | `local`, `false`, Guide (`가이드`), `none` | Discover, Story, Edit / Coordinator, Scout, Director | Locates candidate cut ranges inside permitted transcripts before visual and audio verification | Permitted transcript to candidate cuts confirmed against video, sound, and post-line expression | Skip finalizing cuts from transcript text alone. Never auto-cut silent gaps or filler words |

## Engine workshop (5 Skills)

These 5 Skills translate editorial structure, rights-cleared visual assets, sound and color adjustments, caption styling, and foreground or background separation into local Workshop settings.

| Skill | Origin, Mod, Use, Engine | Stage and role | Purpose and selection reason | Input to output | Skip condition and prohibition |
|---|---|---|---|---|---|
| [`video-editing`](../.agents/skills/video-editing/SKILL.md) | `lock`, `true`, Guide (`가이드`), `workshop` | Story, Pilot, Edit / Director | Orders events, dialogue, and reactions into `edit.json` around what changes in each scene | `moments.md`, `story.md`, and permitted samples to sound-first cut order and picture trims in `edit.json` | Drop any cut whose removal leaves the story intact. Never impose target runtimes or automatic cutting rules |
| [`media-use`](../.agents/skills/media-use/SKILL.md) | `lock`, `true`, Optional (`선택`), `workshop` | Pilot, Edit, Polish / Director | Places verified images and icons in Workshop composition while keeping faces and sightlines clear | Rights-cleared local assets to non-obstructing placements in `edit.json` | Skip when footage carries the scene alone. Never add music, voice, or sound effects, and never search or download assets |
| [`ffmpeg`](../.agents/skills/ffmpeg/SKILL.md) | `local`, `false`, Guide (`가이드`), `workshop` | Pilot, Edit, Polish / Director | Converts dialogue clarity, room tone, color balance, and audio seam fixes into Workshop parameters | Permitted sound and frame checks to volume, short seam fades, low-end trim, and base-up color settings | Skip when ungraded footage and raw dialogue sound clean. Never write arbitrary filters or add music or sound-effect tracks |
| [`remotion-captions`](../.agents/skills/remotion-captions/SKILL.md) | `lock`, `true`, Priority 1 (`P1`), `workshop` | Pilot, Edit, Polish / Director | Designs readable typography, sense-based two-line breaks, and placement for Workshop-rendered dialogue captions | Workshop speech text and framing to legible-from-frame-one caption style moved clear of lower-frame faces | Skip heavy text animation. Workshop controls speech timing and text, and drawn graphics never replace dialogue captions |
| [`object-separation`](../.agents/skills/object-separation/SKILL.md) | `local`, `false`, Priority 2 (`P2`), `workshop` | Edit, Polish / Director | Plans margins and front-to-back depth between moving people and essential text | Subject motion and layout needs to foreground or background layering instructions for Workshop | Skip behind-subject placement when hair or hands block text, choosing foreground or another cut. Only Workshop computes separation, and it never reduces or replaces privacy blur |

## Engine remotion (7 Skills)

These 7 Skills govern deterministic TSX graphics rendered inside the isolated offline VM. Choose them only when existing cuts and standard Workshop captions are insufficient.

| Skill | Origin, Mod, Use, Engine | Stage and role | Purpose and selection reason | Input to output | Skip condition and prohibition |
|---|---|---|---|---|---|
| [`remotion-best-practices`](../.agents/skills/remotion-best-practices/SKILL.md) | `lock`, `true`, Priority 1 (`P1`), `remotion` | Pilot, Edit, Polish / Director | Decides whether a TSX graphic is needed and splits it into deterministic pieces driven by frame, size, duration, and fixed seed | Scene graphic requirement to scoped deterministic TSX structure | Skip whenever cuts or standard captions suffice. Never use system clock or varying randomness, and follow top-level registration over same-named nested guides |
| [`remotion-markup`](../.agents/skills/remotion-markup/SKILL.md) | `lock`, `true`, Priority 1 (`P1`), `remotion` | Pilot, Edit, Polish / Director | Writes TSX layout and frame motion starting from the longest-held still frame with proportional sizing | Graphic spec and kit helpers to ratio-scaled TSX source matching preview and master framing | Skip when no TSX graphic is built. Never read original footage, person coordinates, or external addresses |
| [`remotion-render`](../.agents/skills/remotion-render/SKILL.md) | `lock`, `false`, Priority 1 (`P1`), `remotion` | Edit, Polish / Director and Coordinator | Verifies single-piece output parameters for transparent VM rendering | Single TSX graphic request to 30 fps, silent, transparent render specification for required duration only | Skip when no new TSX graphic renders. Run only in the isolated renderer, and never render full cuts or Master |
| [`remotion-studio`](../.agents/skills/remotion-studio/SKILL.md) | `lock`, `false`, Optional (`선택`), `remotion` | Edit, Polish, Review / User and Director | Lets the user inspect an isolated graphic alone and send revision notes back to the Director | Isolated TSX graphic to user feedback applied by the Director in source files | Skip when Pilot or preview review suffices. Never modify an edit through autosave |
| [`remotion-elements`](../.agents/skills/remotion-elements/SKILL.md) | `lock`, `false`, Priority 1 (`P1`), `remotion` | Edit, Polish / Director | Reuses a rights-verified local element after stripping layers and motion unneeded for the scene | Approved local element to trimmed scene-ready TSX component | Skip when drawing fresh is simpler or no graphic is needed. Fetching external elements requires explicit user approval |
| [`remotion-maps`](../.agents/skills/remotion-maps/SKILL.md) | `lock`, `false`, Priority 2 (`P2`), `remotion` | Edit, Polish / Director | Shows travel sequence and direction with an allowed local map or schematic line and public Workshop place names | Permitted local map or route sketch to simplified movement graphic | Skip when footage or place `titles` already orient viewers. Never use real coordinates or request external map tiles |
| [`remotion-motion-graphics`](../.agents/skills/remotion-motion-graphics/SKILL.md) | `lock`, `false`, Priority 1 (`P1`), `remotion` | Edit, Polish / Director | Plans easing curves and staggered entrances anchored to speech, action, or reaction with adequate hold time | Multi-element cues to prioritized reveal timing | Skip when a still frame communicates better. Never inflate layers or keep the screen moving continuously |

## Engine hyperframes (3 Skills)

These 3 Skills handle deterministic HTML, CSS, and SVG graphic pieces rendered in the isolated offline VM when web markup is cleaner than TSX.

| Skill | Origin, Mod, Use, Engine | Stage and role | Purpose and selection reason | Input to output | Skip condition and prohibition |
|---|---|---|---|---|---|
| [`hyperframes`](../.agents/skills/hyperframes/SKILL.md) | `lock`, `true`, Priority 2 (`P2`), `hyperframes` | Edit, Polish / Director | Builds one silent transparent HTML, CSS, and SVG graphic from a finished still frame with frame-numbered enter, hold, and exit phases | Graphic concept to deterministic frame-indexed HTML, CSS, and SVG piece | Skip when no isolated renderer exists or TSX or plain captions fit better. Never mix another engine into the same piece |
| [`hyperframes-cli`](../.agents/skills/hyperframes-cli/SKILL.md) | `lock`, `false`, Priority 2 (`P2`), `hyperframes` | Edit, Polish / Director and Coordinator | Checks export and format-conversion parameters for isolated transparent graphic rendering | Graphic ID, dimensions, and frame count to isolated renderer export request | Skip when no HyperFrames graphic renders. Never upload, open public previews, run remote renders, or transmit usage data |
| [`hyperframes-registry`](../.agents/skills/hyperframes-registry/SKILL.md) | `lock`, `false`, Priority 2 (`P2`), `hyperframes` | Edit, Polish / Director | Finds a pre-approved local HTML, CSS, and SVG block, copies it under a new ID, and leaves the original intact | Approved local block to newly named modified copy, or blank file if none fits | Skip when no local block matches and draw from a blank file instead. Never download new blocks or send feedback |

<a id="choose-by-scene"></a>

## An example from a conversation

Consider `S001` `[10000, 14000)` sampled at 12 fps and placed at edit time `[2000, 6000)`, where one person asks "이제 갈까?" and the other smiles late. During observation and editing, `watch` logs viewed frames separately from absent direct audio, `video-editing` anchors the cut around the delayed smile, `ffmpeg` checks speech clarity and adds a short seam fade if needed, and `remotion-captions` sets readable two-line styling for Workshop. Because the face reads clearly and the user requested no chapter list in chat, `remotion-best-practices`, `hyperframes`, `media-use`, and `yt-chapters` stay skipped.

<a id="maintenance"></a>

## When to leave a skill out

Stop before applying a Skill when its scope is unmet, including `별도 요청` Skills without an explicit user chat request, taste Skills during Pilot comparison, graphic engine Skills without an isolated VM renderer, or assets lacking confirmed rights. Never treat a Skill lookup as delegation or automatic execution.

Next, pick only the Skills required for the current stage and engine, apply their output directly to `edit.json`, `gfx/`, or user chat as scoped, and hand off to Coordinator adoption or user review.

## Keep reading

[Operating skills](https://github.com/soom-kang/film-flow/blob/v1.7.0/docs/skills.md) · [Engines and dependencies](engines.md) · [Editing materials](materials.md)

[Project skill index](../workshop/skill-index.json)
