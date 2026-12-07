#!/usr/bin/env python3
"""Build a 3D living value stream map (one self-contained HTML page) from a process JSON file.

Usage:
    python scripts/build_vsm.py process.json -o living-vsm.html

The script validates the process file, computes every VSM number, writes the page,
and prints the numbers as JSON. Report numbers from that output only.
No third-party packages are needed.
"""
import argparse
import json
import math
import sys
from pathlib import Path

TEMPLATE = Path(__file__).resolve().parent.parent / "assets" / "template.html"

# What the page knows how to draw. See references/process-schema.md.
SHAPES = ("bottle", "jar", "can", "box", "bag", "part", "document")
ACTIONS = ("rinse", "fill", "cap", "label", "inspect", "pack", "press", "cut", "weld", "paint",
           "heat", "mix", "assemble", "test", "manual", "work")


class ProcessError(ValueError):
    pass


def _num(obj, key, where, *, required=False, minimum=None, default=None, exclusive=False):
    value = obj.get(key, default)
    if value is None:
        if required:
            raise ProcessError(f"{where}: '{key}' is required.")
        return None
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
        raise ProcessError(f"{where}: '{key}' must be a number, got {value!r}.")
    if minimum is not None and (value <= minimum if exclusive else value < minimum):
        op = ">" if exclusive else ">="
        raise ProcessError(f"{where}: '{key}' must be {op} {minimum}, got {value}.")
    return value


def validate(process):
    if not isinstance(process, dict):
        raise ProcessError("The process file must hold one JSON object.")
    if not str(process.get("title", "")).strip():
        raise ProcessError("'title' is required.")
    demand = process.get("demand")
    if not isinstance(demand, dict):
        raise ProcessError("'demand' is required: {\"units_per_day\": ..., \"available_time_s_per_day\": ...}.")
    _num(demand, "units_per_day", "demand", required=True, minimum=0, exclusive=True)
    _num(demand, "available_time_s_per_day", "demand", required=True, minimum=0, exclusive=True)
    if demand["available_time_s_per_day"] > 86400:
        raise ProcessError("demand: 'available_time_s_per_day' is more than 24 hours. Give seconds of working time per day.")
    steps = process.get("steps")
    if not isinstance(steps, list) or not steps:
        raise ProcessError("'steps' must be a list with at least one step, in flow order.")
    if len(steps) > 14:
        raise ProcessError("This version draws up to 14 steps. Group minor steps together.")
    for index, step in enumerate(steps, 1):
        where = f"steps[{index}]"
        if not isinstance(step, dict) or not str(step.get("name", "")).strip():
            raise ProcessError(f"{where}: 'name' is required.")
        where = f"step '{step['name']}'"
        _num(step, "cycle_time_s", where, required=True, minimum=0, exclusive=True)
        machines = _num(step, "machines", where, minimum=1, default=1)
        if machines != int(machines):
            raise ProcessError(f"{where}: 'machines' must be a whole number.")
        step["machines"] = int(machines)
        operators = _num(step, "operators", where, minimum=0, default=0)
        step["operators"] = int(operators)
        uptime = _num(step, "uptime_pct", where, minimum=0, default=100, exclusive=True)
        if uptime > 100:
            raise ProcessError(f"{where}: 'uptime_pct' cannot be above 100.")
        _num(step, "inventory_before", where, minimum=0, default=0)
        _num(step, "changeover_min", where, minimum=0, default=0)
        if "value_added" in step and not isinstance(step["value_added"], bool):
            raise ProcessError(f"{where}: 'value_added' must be true or false.")
        action = step.get("action", "work")
        if action not in ACTIONS:
            raise ProcessError(f"{where}: 'action' must be one of: {', '.join(ACTIONS)}. Got {action!r}.")
        step["action"] = action
        if step.get("worker") is not None and not str(step["worker"]).strip():
            raise ProcessError(f"{where}: 'worker' must be a name, or left out.")
    counts = process.get("workers") or {}
    if not isinstance(counts, dict):
        raise ProcessError("'workers' must be an object of worker name to head count.")
    used = {step["worker"] for step in steps if step.get("worker")}
    for name, count in counts.items():
        if name not in used:
            raise ProcessError(f"workers: '{name}' is not used by any step. Check the spelling.")
        if isinstance(count, bool) or not isinstance(count, int) or count < 1:
            raise ProcessError(f"workers: head count for '{name}' must be a whole number of 1 or more.")
    product = process.get("product") or {}
    if not isinstance(product, dict):
        raise ProcessError("'product' must be an object, such as {\"shape\": \"bottle\"}.")
    shape = product.get("shape", "part")
    if shape not in SHAPES:
        raise ProcessError(f"product: 'shape' must be one of: {', '.join(SHAPES)}. Got {shape!r}.")
    product["shape"] = shape
    for key in ("color", "liquid_color", "cap_color", "label_color", "paint_color"):
        value = product.get(key)
        if value is not None and not (isinstance(value, str) and len(value) == 7 and value[0] == "#"
                                      and all(c in "0123456789abcdefABCDEF" for c in value[1:])):
            raise ProcessError(f"product: '{key}' must be a color like \"#C8792B\".")
    process["product"] = product
    review = process.get("review")
    if review is not None:
        if not isinstance(review, list) or not 1 <= len(review) <= 6:
            raise ProcessError("'review' must be a list of 1 to 6 findings.")
        for number, finding in enumerate(review, 1):
            if not isinstance(finding, dict):
                raise ProcessError(f"review[{number}] must be an object.")
            for key in ("title", "evidence", "check"):
                if not str(finding.get(key, "")).strip():
                    raise ProcessError(f"review[{number}]: '{key}' is required.")
    _num(process, "finished_goods_inventory", "process", minimum=0, default=0)
    status = process.get("data_status", "estimated")
    if status not in ("estimated", "measured", "mixed"):
        raise ProcessError("'data_status' must be 'estimated', 'measured' or 'mixed'.")
    process["data_status"] = status
    if process.get("lang", "en") not in ("en", "es"):
        raise ProcessError("'lang' must be 'en' or 'es'.")
    return process


def compute(process):
    """Standard current-state VSM arithmetic. All times are seconds of working time."""
    demand = process["demand"]["units_per_day"]
    available = process["demand"]["available_time_s_per_day"]
    takt = available / demand
    steps_out = []
    groups = {}
    head_counts = process.get("workers") or {}
    lead = 0.0
    value_added = 0.0
    process_time = 0.0
    for step in process["steps"]:
        cycle = step["cycle_time_s"]
        machines = step.get("machines", 1)
        uptime = step.get("uptime_pct", 100) / 100
        unit_process = cycle / uptime              # time one machine needs per unit, downtime included
        effective = unit_process / machines        # time the station needs per unit
        capacity = available / effective
        inventory = step.get("inventory_before", 0) or 0
        wait = inventory * takt                    # inventory expressed as time at the demand rate
        lead += wait + cycle
        process_time += cycle
        if step.get("value_added", True):
            value_added += cycle
        if step.get("worker"):
            group = groups.setdefault(step["worker"], {"count": head_counts.get(step["worker"], 1), "indexes": [], "work": 0.0})
            group["indexes"].append(len(steps_out))
            group["work"] += unit_process
        steps_out.append({
            "name": step["name"],
            "worker": step.get("worker"),
            "unit_process_s": round(unit_process, 4),
            "effective_cycle_s": round(effective, 4),
            "capacity_per_day": int(capacity),
            "load_pct": round(effective / takt * 100, 1),
            "over_takt": effective > takt + 1e-9,
            "wait_s": round(wait, 2),
            "wait_days": round(inventory / demand, 3),
        })
    finished = process.get("finished_goods_inventory", 0) or 0
    finished_wait = finished * takt
    lead += finished_wait
    # A person who covers several steps needs the sum of those steps for every unit.
    workers_out = []
    for name, group in groups.items():
        effective = group["work"] / group["count"]
        workers_out.append({
            "name": name,
            "count": group["count"],
            "steps": [steps_out[i]["name"] for i in group["indexes"]],
            "step_indexes": group["indexes"],
            "work_content_s": round(group["work"], 4),
            "effective_cycle_s": round(effective, 4),
            "capacity_per_day": int(available / effective),
            "load_pct": round(effective / takt * 100, 1),
            "over_takt": effective > takt + 1e-9,
        })
    slowest_step = max(range(len(steps_out)), key=lambda i: steps_out[i]["effective_cycle_s"])
    constraint = {
        "kind": "step",
        "name": steps_out[slowest_step]["name"],
        "effective_cycle_s": steps_out[slowest_step]["effective_cycle_s"],
        "steps": [steps_out[slowest_step]["name"]],
        "step_indexes": [slowest_step],
    }
    for worker in workers_out:
        if worker["effective_cycle_s"] > constraint["effective_cycle_s"] + 1e-9:
            constraint = {
                "kind": "worker",
                "name": worker["name"],
                "effective_cycle_s": worker["effective_cycle_s"],
                "steps": worker["steps"],
                "step_indexes": worker["step_indexes"],
            }
    constraint["load_pct"] = round(constraint["effective_cycle_s"] / takt * 100, 1)
    constraint["over_takt"] = constraint["effective_cycle_s"] > takt + 1e-9
    constraint["capacity_per_day"] = int(available / constraint["effective_cycle_s"])
    over_workers = {w["name"] for w in workers_out if w["over_takt"]}
    for index, step in enumerate(steps_out):
        step["is_constraint"] = index in constraint["step_indexes"]
        step["flag_over"] = step["over_takt"] or step["worker"] in over_workers
    bottleneck = max(constraint["step_indexes"], key=lambda i: process["steps"][i]["cycle_time_s"])
    total_inventory = sum((s.get("inventory_before", 0) or 0) for s in process["steps"]) + finished
    diagnostics = diagnose(process, steps_out, workers_out, constraint, takt, available, demand, lead, finished, finished_wait)
    for index, step in enumerate(steps_out):
        step.update(diagnostics["per_step"][index])
    del diagnostics["per_step"]
    return {
        "takt_s": round(takt, 4),
        "lead_time_s": round(lead, 2),
        "lead_time_days": round(lead / available, 3),
        "process_time_s": round(process_time, 2),
        "value_added_s": round(value_added, 2),
        "flow_efficiency_pct": round(value_added / lead * 100, 4) if lead else 0.0,
        "bottleneck_index": bottleneck,
        "bottleneck": constraint["name"],
        "constraint": constraint,
        "line_capacity_per_day": constraint["capacity_per_day"],
        "demand_per_day": demand,
        "meets_demand": not constraint["over_takt"],
        "steps_over_takt": [s["name"] for s in steps_out if s["over_takt"]],
        "workers_over_takt": sorted(over_workers),
        "workers": workers_out,
        "inventory_counted": total_inventory > 0,
        "diagnostics": diagnostics,
        "finished_goods_inventory": finished,
        "finished_goods_wait_s": round(finished_wait, 2),
        "total_inventory_units": total_inventory,
        "steps": steps_out,
    }


def diagnose(process, steps_out, workers_out, constraint, takt, available, demand, lead, finished, finished_wait):
    """The numbers a Master Black Belt would ask for next. Arithmetic only: no judgment in here."""
    steps = process["steps"]
    hours = available / 3600
    capacity = constraint["capacity_per_day"]
    gap = max(0, demand - capacity)
    out = {
        "capacity_gap_units_per_day": gap,
        "overtime_min_per_day_to_close_gap": round(gap * constraint["effective_cycle_s"] / 60, 1),
        "wip_growth_per_hour_if_released_at_demand": round(gap / hours, 1),
        "days_until_finished_goods_run_out": round(finished / gap, 1) if gap and finished else None,
    }
    # What the constraint would need in order to meet takt.
    if constraint["kind"] == "step":
        index = constraint["step_indexes"][0]
        step = steps[index]
        machines = step.get("machines", 1)
        uptime = step.get("uptime_pct", 100) / 100
        out["constraint_needs"] = {
            "cycle_time_s_at_current_uptime": round(takt * machines * uptime, 3),
            "cycle_time_reduction_pct": round(max(0.0, 1 - takt * machines * uptime / step["cycle_time_s"]) * 100, 1),
            "uptime_pct_at_current_cycle": round(step["cycle_time_s"] / (takt * machines) * 100, 1),
            "uptime_alone_is_enough": step["cycle_time_s"] / (takt * machines) <= 1 + 1e-9,
            "machines_at_current_cycle_and_uptime": math.ceil(step["cycle_time_s"] / uptime / takt - 1e-9),
        }
    else:
        worker = next(w for w in workers_out if w["name"] == constraint["name"])
        out["constraint_needs"] = {
            "work_content_s_per_unit_at_current_heads": round(takt * worker["count"], 3),
            "work_content_reduction_pct": round(max(0.0, 1 - takt * worker["count"] / worker["work_content_s"]) * 100, 1),
            "heads_at_current_work_content": math.ceil(worker["work_content_s"] / takt - 1e-9),
        }
    # How sure is the bottleneck? Compare with the next slowest resource.
    rivals = [{"kind": "step", "name": s["name"], "effective_cycle_s": s["effective_cycle_s"], "load_pct": s["load_pct"],
               "capacity_per_day": s["capacity_per_day"]}
              for i, s in enumerate(steps_out) if not (constraint["kind"] == "step" and i == constraint["step_indexes"][0])]
    rivals += [{"kind": "worker", "name": w["name"], "effective_cycle_s": w["effective_cycle_s"], "load_pct": w["load_pct"],
                "capacity_per_day": w["capacity_per_day"]}
               for w in workers_out if not (constraint["kind"] == "worker" and w["name"] == constraint["name"])]
    if rivals:
        runner = max(rivals, key=lambda r: r["effective_cycle_s"])
        runner["margin_pct"] = round((1 - runner["effective_cycle_s"] / constraint["effective_cycle_s"]) * 100, 1)
        out["next_constraint"] = runner
    # Where the lead time sits.
    waits = [{"location": f"before {s['name']}", "units": steps[i].get("inventory_before", 0) or 0, "wait_s": s["wait_s"]}
             for i, s in enumerate(steps_out)]
    waits.append({"location": "finished goods", "units": finished, "wait_s": round(finished_wait, 2)})
    for item in waits:
        item["share_of_lead_time_pct"] = round(item["wait_s"] / lead * 100, 1) if lead else 0.0
        item["days_of_demand"] = round(item["units"] / demand, 2)
    out["waits_ranked"] = sorted((w for w in waits if w["units"]), key=lambda w: -w["wait_s"])
    first = min(constraint["step_indexes"])
    last = max(constraint["step_indexes"])
    out["inventory_position"] = {
        "at_or_before_constraint_units": sum((steps[i].get("inventory_before", 0) or 0) for i in range(0, last + 1)),
        "after_constraint_units": sum((steps[i].get("inventory_before", 0) or 0) for i in range(last + 1, len(steps))),
        "finished_goods_units": finished,
    }
    out["steps_faster_than_constraint_upstream"] = [
        {"name": steps_out[i]["name"], "capacity_per_day": steps_out[i]["capacity_per_day"],
         "excess_over_constraint_per_day": steps_out[i]["capacity_per_day"] - capacity}
        for i in range(0, first) if steps_out[i]["capacity_per_day"] > capacity]
    # Time left for changeovers once demand is covered.
    per_step = []
    for i, s in enumerate(steps_out):
        spare = available - demand * s["effective_cycle_s"]
        changeover = (steps[i].get("changeover_min", 0) or 0) * 60
        entry = {"spare_min_per_day": round(spare / 60, 1), "idle_pct": round(max(0.0, 100 - s["load_pct"]), 1)}
        if changeover:
            entry["changeovers_possible_per_day"] = max(0, int(spare // changeover))
            entry["units_lost_per_changeover"] = int(changeover / s["effective_cycle_s"])
        per_step.append(entry)
    out["per_step"] = per_step
    if workers_out:
        work = sum(w["work_content_s"] for w in workers_out)
        out["shared_labor"] = {"work_content_s_per_unit": round(work, 2), "heads_now": sum(w["count"] for w in workers_out),
                               "theoretical_minimum_heads": round(work / takt, 2)}
    estimated = [s["name"] for s in steps if s.get("source", process.get("data_status")) != "measured"]
    out["data"] = {"status": process["data_status"], "steps_not_measured": estimated,
                   "measure_first": constraint["steps"]}
    return out


def build(process, out_path):
    process = validate(process)
    metrics = compute(process)
    template = TEMPLATE.read_text(encoding="utf-8")
    marker = "/*__VSM_DATA__*/null"
    if marker not in template or "__TITLE__" not in template:
        raise ProcessError("assets/template.html is missing its markers. Restore the original file.")
    payload = json.dumps({"process": process, "metrics": metrics}, ensure_ascii=False)
    payload = payload.replace("</", "<\\/")       # keep the JSON from closing the script tag
    title = str(process["title"]).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    html = template.replace(marker, payload).replace("__TITLE__", title)
    if process.get("lang") == "es":
        html = html.replace('<html lang="en">', '<html lang="es">', 1)
    Path(out_path).parent.mkdir(parents=True, exist_ok=True)
    Path(out_path).write_text(html, encoding="utf-8")
    return metrics


def main(argv=None):
    parser = argparse.ArgumentParser(description="Build a 3D living value stream map.")
    parser.add_argument("process", help="path to the process JSON file")
    parser.add_argument("-o", "--out", default="living-vsm.html", help="output HTML path")
    args = parser.parse_args(argv)
    try:
        process = json.loads(Path(args.process).read_text(encoding="utf-8"))
        metrics = build(process, args.out)
    except (ProcessError, json.JSONDecodeError, OSError) as error:
        print(f"ERROR: {error}", file=sys.stderr)
        return 1
    print(json.dumps({"output": str(args.out), "metrics": metrics}, indent=2, ensure_ascii=False))
    if not process.get("review"):
        print("NOTE: no 'review' in the process file yet. Read metrics.diagnostics, write the Black Belt review "
              "(references/black-belt-review.md), add it to the process file and build again.", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
