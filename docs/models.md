# Models and roles

**English** · [한국어](models.ko.md) · [Film Me](../README.md) · [Guide](README.md)

In [the harbor film](workflow.md#the-harbor-film), Astra 6.3 coordinates. Astra 6.3 and Claude Opus 5.6 each make a Pilot. You choose the cut you like, and that Director stays to the end. The Coordinator manages sessions, models and assignments. You never look up a session or confirm a setting.

![The Coordinator manages the Run, the Director edits, the Audience watches and specialists join only as needed.](figures/roles.svg)

[Full-size figure](figures/roles.svg) · [HTML source](figures/roles.html)

## Model assignments

Orca uses `--agent` for the agent, `--model` for the model ID and `--effort` for reasoning effort. The [Film Flow role table](https://github.com/soom-kang/film-flow/blob/main/skills/film-flow/SKILL.md#roles-and-models) is the source for these assignments.

| Role | When | Job | `--agent` | `--model` | `--effort` |
| --- | --- | --- | --- | --- | --- |
| Coordinator | From request to final file | Open and manage the Run, request output | `codex` | `gpt-6.3-astra` | `xhigh` |
| Astra Director | Named or competing | Direct from story to finish | `codex` | `gpt-6.3-astra` | `xhigh` |
| Opus Director | Named or competing | Direct from story to finish | `claude` | `claude-opus-5-6` | `xhigh` |
| Audience for Astra | Optional | Give first impressions | `claude` | `claude-opus-5-6` | `high` |
| Audience for Opus | Optional | Give first impressions | `codex` | `gpt-6.3-astra` | `high` |
| Scout | Optional, large shoots | Observe footage for the Director | `antigravity` | `gemini-helium` | `medium` |
| Close look | Optional, where the Scout is uncertain | Resolve ambiguous action | `antigravity` | `gemini-4-neon` | `high` |
| Technical advice | Optional codec or render blocker | Read sanitized errors and suggest remedies, without editing or writing code | `codex` | `gpt-6.2-sol` | `medium` |

## When a model is unavailable

| Unavailable | What happens |
| --- | --- |
| Scout, Close look or Audience | The role is skipped and production continues |
| One of two candidates, no Director named | Local preparation finishes, then you are asked whether to go ahead with the available Director |
| One candidate, and you already named the other | Work continues without a question |
| The Director you need | Local preparation goes as far as it can. The limitation is explained |
| Both candidates | Work stops there. No other model is substituted automatically |

Changing a named model or adding cost is always your decision.

## What each role works with

| Role | Material |
| --- | --- |
| Coordinator | Your request, progress records and what it needs to assign work |
| Director | Assigned source samples and excerpts from the Director's own edit, including both sides of each cut |
| Competing candidates | The same event, frame times, permitted transcripts and levels. Neither sees the other's cut |
| Scout, Close look | Samples and permitted sound evidence from assigned source intervals |
| Audience | Samples from one full preview and a short description of the intended viewer |
| Technical adviser | Sanitized errors only |

Material goes out by cut, not by folder. Scenes and sound an assignment needs may reach that model's provider, and the first reply tells you so once. Exclude a folder, scene, model or all external transfer in your request, and that limit applies before work is assigned.

### What actually reaches a session

For contract 1.4, [Workshop](../workshop/README.md#observe) prepares frames in time order, levels and optional local transcripts for permitted intervals. The worker opens them with its own tools. A file path or local player cannot establish what reached the model.

- **Helium and Neon** use the samples and sound their tools return. Frame density and sound access can vary.
- **Astra** uses an image tool and reads timing and text. A supported audio format alone cannot establish direct listening.
- **Opus** reads images and text. It can estimate when a line ends and leaves voice quality and the mix for you to judge.

No WAV goes to the Coordinator's first observation, a Pilot or Opus. On other assignments the Coordinator must confirm a permitted audio tool for that session first. Only a tool returning the sound itself counts as direct listening. The film keeps its recorded sound.

## Session count

A named Director needs two sessions, Coordinator and Director. A comparison adds one candidate. Scout, Close look, Audience and technical advice add a session each when used. The unsuccessful candidate stops after the Pilot. The chosen Director keeps the same session, so the timing of the joke carries into the last cut.

## The Audience's response

A fresh Audience session reads the assigned preview's samples in order once. It receives no sources, edit, maker names or production notes. It marks what it missed and gives impressions with times only for the part it received. If it missed why your friend left, compare that reaction with your own. These optional notes never delay your decision.

## How calls are limited

Small shoots skip the Scout. Both candidates work on the same short event. Rendering, compositing and tracking run locally without a model, though writing or revising graphic source may require more calls. The final file uses Workshop alone. Savings and turnaround have yet to be measured on real footage.

## Resume only: contracts 1.0–1.3

These rules continue a Run started before v1.4.0 with its [original skill](https://github.com/soom-kang/film-flow/blob/v1.3.0/skills/film-flow/SKILL.md#roles-and-models).

![An Opus Audience watches an Astra edit and an Astra Audience watches an Opus edit. Each watches once.](figures/audience.svg)

[Full-size figure](figures/audience.svg) · [HTML source](figures/audience.html)

- Record requested and reported model and effort separately. On a mismatch, pause that role and ask the user.
- Each session sees only its own released copies. Even the Coordinator cannot inspect originals or another role's copies. Bind each packet to one role, model, session and purpose. A different session or model requires stopping the role, retiring the packet, revoking permission and starting afresh. See [grant, release and delivery](../workshop/README.md#grant-release-and-deliver).
- The Audience is a required session in these Runs. It watches the first safe full `preview.mp4` once without rewinding. You see the response only after watching the same cut in full. Both files must have the same hash. If a face or voice cannot be released to the Audience, hold Review. If a drawing appears, watch the whole file first, then release it personally from your terminal.
- Obtain permission for each additional call and transfer. Limit Close look to 10% of total source duration observed in Discover. The default paid budget is zero. Pause if usage cannot be measured or the next call could exceed the total limit.
- Keep personal taste, cards, skills, materials, kits, shared folders and release records away from both competitors and the Audience. In Protected, stop before access if tools cannot enforce isolation.
