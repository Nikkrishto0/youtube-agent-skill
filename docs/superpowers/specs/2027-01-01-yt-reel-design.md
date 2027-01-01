# /yt-reel: topic in, finished Short out

Status: built. No real video has been made with it yet.

## Intent

The pack can cut Shorts out of an existing long video (`/yt-shorts`) but cannot make an original
one. `/yt-reel` takes a topic and ends with a vertical MP4 that is ready to upload, for a channel
with no on-camera presenter.

**Goals**
- One command from topic to finished video, with a script strong enough to deserve the spend.
- No credit spent before the user has approved the script and an itemised price.
- About 145 vidIQ credits for a 45-second Short.

**Non-goals:** uploading or scheduling, bulk generation, long videos, choosing a niche for the user.

**Anti-goals:** generic, repetitive videos; invented facts or numbers; surprise charges.

## Approaches considered

Prices are estimates for 45 seconds, from vidIQ's price list on 2027-01-01.

| Approach | Credits | Trade-off |
| --- | --- | --- |
| 1. Every shot AI-generated | ~310 | Most original picture, but costly, and redos multiply the cost |
| **2. Mixed (chosen by the user)** | ~145 | AI where viewers decide to stay, stock elsewhere; styles must be matched |
| 3. All stock footage | ~50 | Cheapest, but looks like many other channels |

## How a run goes

1. **Topic check.** Say plainly if the idea is weak, and offer a sharper angle. Ask for a source for
   any factual claim, or look one up and show it. Read `~/.claude/youtube/voice.md` if it exists.
2. **Hooks.** Write five, score them with the existing `yt-script/hookscore.py`, show the best two.
3. **Script**, always in this order:
   Hook -> Lock-in Zone -> Body Block 1 -> Re-hook 1 -> Body Block 2 -> Re-hook 2 ->
   Body Block 3 (optional) -> Closing (optional) -> CTA with an aligned lead magnet.
   If the user has no lead magnet, propose one and mark it as not made yet.
4. **Approval 1: the script.** Nothing has been spent at this point.
5. **Shot list.** A new picture every 3-4 seconds; AI clips may hold for 5.

   | Shots in a 45 s Short | Source | Used for |
   | --- | --- | --- |
   | 2 | AI video, 5 s each, 768p | the hook and the payoff |
   | 3 | AI image with slow zoom | ideas stock cannot show |
   | about 7 | stock video, portrait | everything else |

   One written look (palette, light, mood) goes into every AI prompt and guides the stock choice.
6. **Approval 2: the price.** Live prices and balance, itemised, with a maximum total.
7. **Make it.** Voiceover first, then fit the shot lengths to its real duration, then pictures, then
   assembly with captions.
8. **Check it.** Length, captions, sound, and that each picture fits its line. Report any defect.
9. **Hand over.** Video link, title, description, stock credits, and a reminder to use YouTube's
   altered-content setting when realistic AI footage needs it. Last line: **ship it, or change it?**

## Expected cost (45 s)

| Item | Credits |
| --- | --- |
| Voiceover, up to 1,000 characters | 28 |
| 2 AI clips, 5 s at 768p | 60 |
| 3 AI images | 36 |
| Stock searches, about 8 | 8 |
| Assembly | 12 |
| **Total** | **144** |

## Rules

- The price approval covers the itemised list only. A redo, an extra shot or a higher live price is
  a new question.
- If the balance is short, say so and offer a shorter video or more stock. Never start a partial one.
- If one shot fails, keep what was paid for and retry only after asking.
- If vidIQ is not connected, hand over the script, shot list and prompts instead of a video.
- Credit every stock creator with a link to the source page.
- Default: 45 seconds, 60 at most, English. The user can override any of these.

## What gets added

- `skills/yt-reel/SKILL.md`: the workflow above.
- `skills/yt-reel/reelplan.py`: a plain Python 3 checker with no dependencies. It reads the plan as
  JSON and reports sections missing or out of order, a script too long for its length, shots held
  too long, missing stock credits, and the estimated cost.
- Tests for the checker.
- README and plugin listing: twelve skills, seven tools, and a clear note that this skill alone needs
  a connected vidIQ account and spends credits.

Existing skills do not change.

## Calls made here, open to correction

- vidIQ does the generation and assembly, because one account covers every step.
- AI clips are 768p, not the cheaper 480p draft, because they carry the hook.
- The first real video is a separate step after the build, with its own price approval.

## Left to the builder

The plan's JSON field names, the checker's message wording, and the prompt templates.
