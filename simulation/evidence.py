"""Fingerprint source, inputs and evidence. Run after regenerating the studies."""

from hashlib import sha256
from pathlib import Path
import json
import sys

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "results/review_manifest.json"
STUDIES = {
    "simulation.value_motion": dict(
        seeds=[42], tables=["value_motion", "value_coupon"]
    ),
    "simulation.value_phase": dict(seeds=[42], tables=["value_phase"]),
    "simulation.value_limits": dict(tables=["value_limits"]),
    "simulation.value_cost": dict(
        tables=["value_cost", "value_path"], inputs=["results/system_cost.csv"]
    ),
    "simulation.cost_audit": dict(
        tables=["value_audit", "value_targets", "value_drivers"],
        inputs=["results/system_cost.csv"],
    ),
    "simulation.game_review": dict(
        seeds=[42], tables=["game_review"], inputs=["simulation/fixtures/stress.san"]
    ),
    "simulation.system_review": dict(
        tables=["system_coupon", "system_network", "system_cost", "system_prototype"]
    ),
    "simulation.power.readout": dict(
        seeds=[12, 13],
        tables=["sense_readout"],
        inputs=[
            f"viewer/runs/{key}.json"
            for key in ("line0", "line2", "line6", "policy3", "stall1", "power0")
        ],
    ),
    "simulation.motion.diagnose": dict(
        seeds=[811, 977, 1001, 1003], tables=["sense_diagnosis", "sense_refine"]
    ),
    "simulation.induction": dict(seeds=[1181], tables=["sense_disc", "sense_cold"]),
    "simulation.motion.scan": dict(
        seeds=[101, 307, 509, 811, 977, 1001, 1002, 1003],
        tables=["sense_scan", "sense_holdout"],
        catalog="scans",
    ),
    "simulation.pickup": dict(
        seeds=[471],
        tables=[
            "sense_passive",
            "sense_active",
            "sense_windows",
            "sense_costs",
            "sense_occupancy",
        ],
    ),
    "simulation.motion.bench": dict(
        seeds=[42, 43], tables=["sense_loop", "sense_regimes"], catalog="sensing"
    ),
    "simulation.motion.launch": dict(seeds=[42, 43, 71], tables=["breakaway"]),
    "simulation.motion.authority": dict(tables=["authority"]),
    "simulation.motion.storage_study": dict(
        seeds=[42, 43, 71, 1701], tables=["storage_rank"]
    ),
    "simulation.motion.feedback_study": dict(
        seeds=[42, 43, 71], tables=["feedback"], catalog="feedback"
    ),
    "simulation.construction": dict(tables=["seams", "stiffness"]),
    "simulation.motion.matched": dict(
        seeds=[42, 43], tables=["matched"], catalog="matched"
    ),
    "simulation.gap": dict(
        seeds=[42, 43], tables=["gap_stack", "gap_motion", "gap_factors"], catalog="gap"
    ),
    "simulation.sensing": dict(
        seeds=[817],
        tables=["sensing"],
        input="viewer/runs/power1.json",
        trace="viewer/runs/localization.json",
    ),
}


def manifest():
    paths = [ROOT / "requirements.txt", *sorted((ROOT / "simulation").rglob("*.py"))]
    for item in STUDIES.values():
        paths.extend(ROOT / "results" / f"{key}.csv" for key in item["tables"])
        paths.extend(ROOT / name for name in item.get("inputs", []))
        if "catalog" in item:
            catalog = ROOT / "viewer/runs" / (item["catalog"] + ".json")
            paths.append(catalog)
            paths.extend(
                catalog.parent / r["file"] for r in json.loads(catalog.read_text())
            )
        elif "input" in item:
            paths.extend(ROOT / item[k] for k in ("input", "trace"))
    return dict(
        source="simulation",
        python="3.14",
        studies=STUDIES,
        sha256={
            str(p.relative_to(ROOT)): sha256(p.read_bytes()).hexdigest() for p in paths
        },
    )


if __name__ == "__main__":
    if sys.argv[1:] == ["--check"]:
        saved = json.loads(MANIFEST.read_text())["sha256"]
        current = manifest()["sha256"]
        changed = sorted(
            k for k in saved.keys() | current.keys() if saved.get(k) != current.get(k)
        )
        if changed:
            raise SystemExit(
                "Review evidence changes before refreshing: " + ", ".join(changed)
            )
    elif sys.argv[1:] == ["--write"]:
        MANIFEST.write_text(json.dumps(manifest(), indent=2) + "\n")
    else:
        raise SystemExit("Specify --check or --write")
