from collections import defaultdict
from decimal import Decimal


def ev_value(value, field, low, high):
    if type(value) not in (int, float) or not low <= value <= high:
        raise ValueError(f"{field} must be a finite number from {low} to {high}")
    return Decimal(str(value))


def label(record, field):
    value = record[field]
    if not isinstance(value, str) or not 1 <= len(value.strip()) <= 200:
        raise ValueError(f"{field} must contain 1 to 200 characters")
    return value.strip()


def analyze(data):
    targets = data["targets_ev"]
    frames = data["frames"]
    if not isinstance(targets, list) or not 2 <= len(targets) <= 15:
        raise ValueError("targets_ev must list 2 to 15 bracket values")
    if not isinstance(frames, list) or not 1 <= len(frames) <= 10000:
        raise ValueError("frames must list 1 to 10000 exposure records")
    targets = sorted(ev_value(value, "target EV", -24, 24) for value in targets)
    tolerance = ev_value(data["tolerance_ev"], "tolerance_ev", 0, 2)
    if any(right - left <= 2 * tolerance for left, right in zip(targets, targets[1:])):
        raise ValueError("target EV values must be spaced more than twice the tolerance apart")

    scenes = defaultdict(list)
    names = set()
    for frame in frames:
        name = label(frame, "file")
        if name in names:
            raise ValueError("file names must be unique across all scenes")
        names.add(name)
        observed = ev_value(frame["ev"], "frame EV", -24, 24)
        scenes[label(frame, "scene")].append((name, observed))

    stacks = []
    for scene, observations in sorted(scenes.items()):
        candidates = defaultdict(list)
        outside = []
        for name, ev in observations:
            match = next((target for target in targets if abs(ev - target) <= tolerance), None)
            if match is None:
                outside.append({"file": name, "ev": float(ev)})
            else:
                candidates[match].append((abs(ev - match), name, ev))

        matches, missing, extras = [], [], []
        for target in targets:
            ranked = sorted(candidates[target])
            if not ranked:
                missing.append(float(target))
                continue
            _, name, ev = ranked[0]
            matches.append({"target_ev": float(target), "file": name, "observed_ev": float(ev),
                            "offset_ev": float(ev - target)})
            extras.extend({"target_ev": float(target), "file": file, "observed_ev": float(value)}
                          for _, file, value in ranked[1:])
        stacks.append({"scene": scene, "missing_ev": missing, "matched": matches, "extra": extras,
                       "outside_tolerance": sorted(outside, key=lambda frame: frame["file"])})

    return {"reshoot_scenes": [s["scene"] for s in stacks if s["missing_ev"]],
            "scene_count": len(stacks), "complete_stacks": sum(not stack["missing_ev"] for stack in stacks),
            "frame_count": len(frames), "stacks": stacks}

if __name__ == "__main__":
    import json
    from pathlib import Path
    import sys
    try:
        path, = sys.argv[1:]
        result = analyze(json.loads(Path(path).read_text(encoding="utf-8-sig")))
        print(json.dumps(result, ensure_ascii=True, allow_nan=False))
    except (OSError, ValueError, TypeError, KeyError, AttributeError, OverflowError) as error:
        print(f"Invalid input: {error}", file=sys.stderr)
        sys.exit(2)
