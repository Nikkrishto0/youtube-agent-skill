---
name: yt-reel
description: >-
  Turn one topic into a finished vertical Short with no one on camera: a
  scored hook, a sectioned script, a shot list, then the voiceover, pictures
  and captions made and assembled through vidIQ. Use for "make me a Short",
  "make a reel about", "faceless video", "turn this idea into a video". To cut
  Shorts out of a long video that already exists, use yt-shorts.
---

# yt-reel

One topic in, one finished Short out. This is the only skill in the pack that spends money: it uses
credits on the user's own vidIQ account. So it stops twice, once for the script and once for the
price, and **nothing is spent before the second yes**.

```bash
python3 reelplan.py plan.json            # structure, pace and price
python3 reelplan.py plan.json --final    # the same, plus stock credits
```

[example.json](example.json) is a complete plan that passes.

Defaults: 45 seconds, 60 at most, English. The user can change any of them (`--max` raises the
ceiling).

## 1. Test the topic

Read `~/.claude/youtube/voice.md` if it exists. Then judge the topic before writing anything. If it
is weak, too broad or already everywhere, say so plainly and offer one sharper angle.

Every factual claim needs a source: the user's, or one you looked up and can link. No source, no
claim. Never invent a number, a result or a quote.

## 2. Hooks

Write five off [the formulas](../yt-script/hooks.json) and rank them with
`../yt-script/hookscore.py`. Show the best two with their scores and say which you would use. The
scorer only reads English; in another language, judge the same five properties yourself and say that
you did. If yt-script is not installed, do the same.

## 3. Script

Always these sections, in this order:

| section | job |
| --- | --- |
| `hook` | Stop the scroll. One line. |
| `lock-in` | The Lock-in Zone: what they get if they stay, without giving it away. |
| `body-1` | The first real point. |
| `re-hook-1` | A turn that makes leaving feel early. |
| `body-2` | The second point, stronger than the first. |
| `re-hook-2` | Open the last question. |
| `body-3` | Optional. The payoff, if body 2 did not carry it. |
| `closing` | Optional. One line that lands it. |
| `cta` | One ask, tied to a lead magnet on the same subject as the video. |

About 110 words fills 45 seconds. Write for the ear: short sentences, plain words, nothing that
sounds like a brochure.

If the user has no lead magnet, propose one, set `"exists": false`, and tell them it has to be made
before the video goes up. A CTA that promises something that does not exist costs more trust than no
CTA.

**STOP. Show the script and the sources. Get a yes or the changes.** Nothing has been spent.

## 4. Shot list

Write `plan.json` in a working folder, in the shape of the example. Change the picture every 3-4
seconds. For a 45-second Short:

| shots | source | where |
| --- | --- | --- |
| 2 | `ai_video`, up to 5s each | the hook and the payoff |
| 3 | `ai_image` with a slow zoom | ideas no stock library has |
| about 7 | `stock`, portrait | everything else |

Mixed sources look cheap when they do not match. Write one `look` line (palette, light, mood), put it
in every AI prompt, and pick stock that fits it. Show the thing the line is about, not a mood. Keep
text out of AI pictures.

Run `reelplan.py` and fix every `x` before going on.

## 5. Price

Get the live numbers; these calls are free: `vidiq_balance` and `vidiq_generation_models_list`.
Ask for the clip price with the model, its length and `resolution: 768p`, because the plain list
shows the cheaper 480p draft. Put the numbers in the plan as `balance` and `prices` (`ai_video` is per
second), and run `reelplan.py` again. If more than one vidIQ
account is connected, ask which one pays.

**STOP. Show the itemised list, the total and what will be left. Ask for a yes to that total as the
maximum.**

That yes covers the list and nothing else. A redo, an extra shot or a higher live price is a new
question. If the balance is short, do not start: offer a shorter video or more stock.

No vidIQ connected? Hand over the script, shot list and prompts, and say that is where it stops.

## 6. Make it

In this order, because the voice sets the timing:

1. **Voice.** `vidiq_voiceover_list_voices` in the script's language, then
   `vidiq_voiceover_generate` with the whole script as one piece. Put its real length in the plan as
   `voice_seconds`, adjust the shot lengths and re-run `reelplan.py`. If the new lengths raise the
   price past the approved total, ask.
2. **Stock.** `vidiq_find_broll`, `orientation: portrait`, one search a shot. Save the creator and
   source page as `credit: {"creator", "url"}`.
3. **AI images.** `vidiq_image_generate`, 9:16, all of them in one call with `setKind: story`.
4. **AI clips.** `vidiq_generate_video` once per clip: 9:16, `draft: false` for 768p,
   `voiceover: off_not_suited`. It should quote one clip at the price in the plan. If it offers a
   longer plan or another price, do not accept it; ask.
5. **Assemble.** `vidiq_compose`, `format: vertical`, the voiceover's `mcpJobId`, scenes in order,
   a gentle `kenBurns` move on stills. Leave `captions` out to get the default ones. Not
   every account has those yet: if the result says none were added, tell the user and offer `text`
   overlays instead, at the price of another assembly.

Poll with `vidiq_job_poll`. Never repeat a paid call because it is slow: poll the same job. If one
fails, check that it was refunded, keep everything else, and ask before trying again.

## 7. Check it

Run `reelplan.py plan.json --final`, then look at the finished video. Download it and pull a frame
per shot with ffmpeg if you can. If you cannot, offer `vidiq_video_watch` on the file and say what it
costs. Check that:

- it is vertical and the voice is not cut off at the end
- captions are there, readable and spelled right
- each picture shows what its line says
- AI shots have no mangled hands, faces or text

Report what you could not check. Do not call it finished if something is wrong: say what, and what
fixing it costs.

## What to hand back

- the video link, and a reminder to download it, because links can expire
- a title run through `../yt-package/title.py`, and a short description with the sources
- the stock credits, ready to paste into the description
- credits spent, and credits left
- whether the lead magnet still has to be made
- if an AI shot could pass for real footage, a reminder to turn on YouTube's altered-content setting

## One at a time

Do not batch these. YouTube can refuse to monetise repetitive, mass-produced content, and the same
template with the noun swapped is exactly that. If a new topic is coming out as the last video again,
say so.

## The gate

Nothing here publishes. This skill makes the file and you upload it. The last line of every run is
the question: **ship it, or change it?**
