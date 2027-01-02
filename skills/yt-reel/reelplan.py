#!/usr/bin/env python3
"""reelplan.py - check a Short's plan and price it before you spend a credit.

    python3 reelplan.py plan.json            # before approval: structure, pace, price
    python3 reelplan.py plan.json --final    # before hand-over: stock credits must be filled in
    python3 reelplan.py plan.json --max 90   # allow more than 60 seconds
    python3 reelplan.py plan.json --json

Exit code: 0 clean, 1 something to fix, 2 the plan could not be read.

The plan's shape is in example.json. Three optional fields make the check sharper:
"voice_seconds" (the real voiceover length, once it exists), "balance" (credits left) and
"prices" (live prices, which replace the defaults below).

The price is an ESTIMATE from vidIQ's list on 2027-01-01. Prices move. Check the live ones first.
"""
import argparse, json, math, re, sys

ORDER = ["hook", "lock-in", "body-1", "re-hook-1", "body-2", "re-hook-2", "body-3", "closing", "cta"]
OPTIONAL = {"body-3", "closing"}
HOLD = {"ai_video": 5, "ai_image": 4, "stock": 4}       # longest a picture stays up, in seconds
WORDS_PER_SECOND = 150 / 60
MIN_CLIP = 4                                            # shortest AI clip vidIQ makes
PRICES = {
    "voiceover": 28,   # per started 1,000 characters
    "ai_video": 6,     # per second at 768p
    "ai_image": 12,    # each
    "stock": 1,        # per search
    "assembly": 1,     # per started 4 seconds, minimum 2
}


def number(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v)


def validate(plan):
    if not isinstance(plan, dict):
        raise ValueError("the plan must be a JSON object")
    for key in ("script", "shots"):
        rows = plan.get(key)
        if not isinstance(rows, list) or not rows or not all(isinstance(r, dict) for r in rows):
            raise ValueError(f'"{key}" must be a list with at least one entry')
    for i, s in enumerate(plan["script"], 1):
        if s.get("section") not in ORDER:
            raise ValueError(f'script entry {i}: section must be one of {", ".join(ORDER)}')
        if not isinstance(s.get("text"), str):
            raise ValueError(f'script entry {i}: "text" is missing')
    for i, s in enumerate(plan["shots"], 1):
        if s.get("source") not in HOLD:
            raise ValueError(f'shot {i}: source must be one of {", ".join(HOLD)}')
        if not number(s.get("seconds")) or s["seconds"] <= 0:
            raise ValueError(f'shot {i}: "seconds" must be a number above 0')
    for key in ("duration", "voice_seconds", "balance"):
        if key in plan and (not number(plan[key]) or plan[key] < 0):
            raise ValueError(f'"{key}" must be a number')
    prices = plan.get("prices", {})
    if not isinstance(prices, dict) or any(k not in PRICES or not number(v) or v < 0
                                           for k, v in prices.items()):
        raise ValueError(f'"prices" may only set numbers for {", ".join(PRICES)}')


def price(plan, runtime):
    p = {**PRICES, **plan.get("prices", {})}
    chars = len(" ".join(s["text"].strip() for s in plan["script"]))
    by = lambda kind: [s for s in plan["shots"] if s["source"] == kind]
    return {
        "voiceover": math.ceil(chars / 1000) * p["voiceover"],
        "ai_video": sum(max(MIN_CLIP, math.ceil(s["seconds"])) for s in by("ai_video")) * p["ai_video"],
        "ai_image": len(by("ai_image")) * p["ai_image"],
        "stock": len(by("stock")) * p["stock"],
        "assembly": max(2, math.ceil(runtime / 4) * p["assembly"]),
    }


def check(plan, final=False, ceiling=60):
    validate(plan)
    issues = []
    add = lambda k, m: issues.append((k, m))
    target = plan.get("duration", 45)
    script, shots = plan["script"], plan["shots"]

    have = [s["section"] for s in script if s["text"].strip()]
    missing = [s for s in ORDER if s not in have and s not in OPTIONAL]
    if missing:
        add("structure", f"missing: {', '.join(missing)}")
    if have != sorted(set(have), key=ORDER.index):
        add("structure", f"each section once, in this order: {' > '.join(ORDER)}")

    magnet = plan.get("lead_magnet")
    if not isinstance(magnet, dict) or not magnet.get("name"):
        add("lead-magnet", "the CTA has nothing to offer - name one, even if it is not made yet")

    if target > ceiling:
        add("duration", f"{target:g}s is over the {ceiling:g}s ceiling")
    # audio tags such as [whispers] are acted, not read out
    spoken = re.sub(r"\[[^\]]*\]", " ", " ".join(s["text"] for s in script)).split()
    measured = "voice_seconds" in plan
    voice = plan["voice_seconds"] if measured else len(spoken) / WORDS_PER_SECOND
    if not measured and voice > target:
        add("too-long", f"{len(spoken)} words run about {voice:.0f}s - cut "
                        f"{math.ceil((voice - target) * WORDS_PER_SECOND)} to fit {target:g}s")

    runtime = sum(s["seconds"] for s in shots)
    if runtime > ceiling:
        add("duration", f"the shots add up to {runtime:g}s, over the {ceiling:g}s ceiling")
    if voice > runtime and (measured or voice <= target):
        add("voice-cut", f"the voice runs {voice:.1f}s but the shots stop at {runtime:g}s")
    for i, s in enumerate(shots, 1):
        if s["seconds"] > HOLD[s["source"]]:
            add("held", f"shot {i} holds {s['seconds']:g}s - {HOLD[s['source']]}s is the limit for {s['source']}")
    bare = [s for s in have if s not in {x.get("section") for x in shots}]
    if bare:
        add("no-picture", f"no shot for: {', '.join(bare)}")

    seen = set()
    for i, s in enumerate(shots, 1):
        if s["source"] != "stock":
            continue
        c = s.get("credit") if isinstance(s.get("credit"), dict) else {}
        if final and not (c.get("creator") and c.get("url")):
            add("credit", f"shot {i} is stock with no creator name and source link")
        if c.get("url") and c["url"] in seen:
            add("repeat", f"shot {i} uses a stock clip that is already in the video")
        seen.add(c.get("url"))

    cost = price(plan, runtime)
    total = sum(cost.values())
    if "balance" in plan and total > plan["balance"]:
        add("balance", f"needs about {total:g} credits, {plan['balance']:g} left - shorten it or use more stock")
    return {"runtime": runtime, "voice": round(voice, 1), "voice_measured": measured,
            "words": len(spoken), "issues": issues, "cost": cost, "total": total}


def show(r):
    kind = "measured" if r["voice_measured"] else "estimated"
    print(f"\n  {r['runtime']:g}s of picture   {r['words']} words   voice {r['voice']:g}s ({kind})\n")
    for k, m in r["issues"]:
        print(f"    x  {k:<12} {m}")
    if not r["issues"]:
        print("    ok structure, pace and pictures all pass")
    print("\n  estimated credits")
    for k, v in r["cost"].items():
        print(f"    {k:<12} {v:>5g}")
    print(f"    {'TOTAL':<12} {r['total']:>5g}\n")


def main():
    a = argparse.ArgumentParser(description="Check and price a Short's plan.")
    a.add_argument("plan")
    a.add_argument("--final", action="store_true", help="also require stock credits")
    a.add_argument("--max", type=float, default=60, help="longest allowed length in seconds")
    a.add_argument("--json", action="store_true")
    a = a.parse_args()
    try:
        with open(a.plan, encoding="utf-8") as f:
            r = check(json.load(f), a.final, a.max)
    except (OSError, ValueError) as e:
        print(f"reelplan: {e}", file=sys.stderr)
        sys.exit(2)
    print(json.dumps(r, indent=1)) if a.json else show(r)
    sys.exit(1 if r["issues"] else 0)


if __name__ == "__main__":
    main()
