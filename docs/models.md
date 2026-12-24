# Models and roles

**English** · [한국어](models.ko.md) · [Film Me](../README.md) · [Guide](README.md)

In [the harbor film](workflow.md#the-harbor-film), Astra 6.3 coordinates. Astra 6.3 and Claude Opus 5.6 each make a Pilot. If you choose Opus, a fresh Astra watches the full preview as the first Audience. Coordinator, candidate and Audience each get a separate session, even when they share a model.

![The Coordinator manages the Run, the Director edits, the Audience watches and specialists join only as needed.](figures/roles.svg)

[Full-size figure](figures/roles.svg) · [HTML source](figures/roles.html)

## Model assignments

Orca uses `--agent` for the agent, `--model` for the model ID and `--effort` for reasoning effort. These are the [Film Flow v1.2.0 assignments](https://github.com/soom-kang/film-flow/blob/v1.2.0/skills/film-flow/SKILL.md#roles-and-models). Adding graphics leaves the role count, session count and three film approvals unchanged.

| Role | When | Job | `--agent` | `--model` | `--effort` |
| --- | --- | --- | --- | --- | --- |
| Coordinator | Brief through Master | Open and manage the Run, initiate Master | `codex` | `gpt-6.3-astra` | `xhigh` |
| Astra Director | Named or competing | Direct Story through Polish | `codex` | `gpt-6.3-astra` | `xhigh` |
| Opus Director | Named or competing | Direct Story through Polish | `claude` | `claude-opus-5-6` | `xhigh` |
| Audience for Astra | Once at Review | Watch with fresh eyes | `claude` | `claude-opus-5-6` | `high` |
| Audience for Opus | Once at Review | Watch with fresh eyes | `codex` | `gpt-6.3-astra` | `high` |
| Scout | Large shoots at Discover | Observe required intervals | `antigravity` | `gemini-helium` | `medium` |
| Close look | Optional, where the Scout is uncertain | Resolve ambiguous action | `antigravity` | `gemini-4-neon` | `high` |
| Technical advice | Optional codec or render blocker | Read sanitized errors and suggest remedies, without editing or writing code | `codex` | `gpt-6.2-sol` | `medium` |

The Coordinator records requested and reported model and effort separately. On a mismatch, pause that role and ask the user. A comparison has one Astra and one Opus candidate. The other candidate stops after Pilot. Keep the selected Director in the same session through Polish to carry the timing of the joke into the last cut. Obtain permission for each additional call and transfer.

## What each role can receive

Each session sees only its own released copies. Even the Coordinator cannot inspect originals or another role's copies.

| Role | Permitted material |
| --- | --- |
| Coordinator | Progress records and, on a small shoot without a Director, one event to observe |
| Director | Assigned protected picture and sound, transcript, place summary, excerpts and full preview for the assigned revision. Once named or selected, your chosen materials, kit, guides and cards |
| Scout, Close look | Protected picture and sound for assigned intervals |
| Competing candidates | Identical protected picture and sound for one event, neutral Brief and shared direction notes |
| Audience | First safe full `preview.mp4` and a short description of the intended viewer |
| Technical adviser | Sanitized errors only |

Authorize faces, voices, models and sessions separately. Before sharing, bind each packet to one role, model, session and purpose and confirm isolation. A different session or model requires stopping the role, retiring the packet, revoking permission and starting afresh. See [grant, release and delivery](../workshop/README.md#grant-release-and-deliver).

## Session count

A small shoot with a named Director uses three sessions, Coordinator, Director and Audience. Add one Scout for a large shoot and one candidate for a comparison. A large shoot with a comparison uses five sessions before any Close look or technical advice. Count calls separately for cost, since a session may make several.

## The first viewing

![An Opus Audience watches an Astra edit and an Astra Audience watches an Opus edit. Each watches once.](figures/audience.svg)

[Full-size figure](figures/audience.svg) · [HTML source](figures/audience.html)

A fresh isolated session gets the preview and a short viewer description. It watches once without rewinding. You see the response only after watching the same cut in full. If the Audience missed why your friend left, compare that reaction with your own before changing the scene. You watch every revision in full. A second independent viewing needs additional approval.

Both files must have the same hash. If a face or voice cannot be released to the Audience, hold Review. A substitute cut would change the viewing. If a drawing appears, watch the whole file first, then release it personally from your terminal. Workshop cannot recognize a face or text drawn into an image.

Keep personal taste, cards, skills, materials, kits, shared folders and release records away from both competitors and the Audience. Stop before access if tools cannot enforce isolation.

## How calls are limited

Small shoots skip Scout. Large shoots limit Close look to 10% of total source duration observed in Discover. Both candidates work on the same short event. The Audience normally watches once. Rendering, compositing and tracking run locally without a model, though writing or revising graphic source may require more calls. Master uses Workshop alone.

These choices limit the workload. Savings and turnaround have yet to be measured on real footage. The default paid budget is zero. Pause if usage cannot be measured or the next call could exceed the total limit. Confirm model and material permissions and each charge alongside the [stage requirements](workflow.md).
