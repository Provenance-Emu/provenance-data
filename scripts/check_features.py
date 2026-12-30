"""Check the shared Plus availability contract and optionally compare Pages."""
import argparse
import json
import os
from pathlib import Path
from urllib.request import Request, urlopen

SOURCE = Path(__file__).resolve().parents[1] / "features/features.json"
LIVE = "https://data.provenance-emu.com/features/features.json"
SHARED = ("iFlyAvailable", "iCubeAvailable")


def unique(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"Duplicate key {key!r}")
        result[key] = value
    return result


def parse(raw):
    doc = json.loads(raw, object_pairs_hook=unique)
    flags = doc.get("features") if isinstance(doc, dict) else None
    if not isinstance(flags, dict) or not flags.keys() >= set(SHARED):
        raise ValueError("Expected features.iFlyAvailable and features.iCubeAvailable")
    # Provenance decodes the whole dictionary, even flags unrelated to Plus.
    for name, flag in flags.items():
        if not isinstance(flag, dict) or type(flag.get("enabled")) is not bool:
            raise ValueError(f"{name}.enabled must be a JSON boolean")
        if name in SHARED and flag.keys() - {"enabled", "description"}:
            raise ValueError(f"{name} must be global. Sibling apps ignore filters.")
        if name.lower() in ("isiflyavailable", "isicubeavailable"):
            raise ValueError(f"Remove unsupported alias {name}")
        for field in ("description", "minVersion", "minBuildNumber"):
            if field in flag and not isinstance(flag[field], str):
                raise ValueError(f"{name}.{field} must be a string")
        for field in ("allowedPlatforms", "allowedAppTypes"):
            values = flag.get(field, [])
            if not isinstance(values, list) or not all(isinstance(v, str) for v in values):
                raise ValueError(f"{name}.{field} must be an array of strings")
    return doc


def report(expected, live=None):
    rows = ["## Plus availability", "| Flag | Git | Published |", "|---|---|---|"]
    for name in SHARED:
        value = expected["features"][name]["enabled"]
        deployed = live["features"][name]["enabled"] if live else "Unchecked"
        rows.append(f"| {name} | {value} | {deployed} |")
    result = "\n".join(rows)
    print(result)
    if summary := os.getenv("GITHUB_STEP_SUMMARY"):
        with open(summary, "a", encoding="utf-8") as output:
            print(result, file=output)
    if live is not None and live != expected:
        raise ValueError("Published features differ from Git. Check Pages deployment and caches.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--live", action="store_true")
    args = parser.parse_args()
    expected = parse(SOURCE.read_bytes())
    published = None
    if args.live:
        request = Request(LIVE, headers={"User-Agent": "Provenance-Emu-Feature-Check/1.0", "Accept": "application/json"})
        with urlopen(request, timeout=15) as response:
            published = parse(response.read())
    report(expected, published)
