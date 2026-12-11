---
name: living-vsm-3d
description: Turn a process description into a 3D living value stream map, an interactive HTML page that shows the real product moving through each step, the work done on it, inventory, takt time, lead time, the bottleneck, and a Master Black Belt review. Use when someone asks for a value stream map, a VSM, a 3D or animated process map, a digital twin of a line, or wants to find the bottleneck in a production or service process.
---

# Living VSM 3D

Build a current-state value stream map that moves. The person describes a process in plain words. You turn it into a small data file, a script computes every number, and the result is one HTML page they can open, rotate and share. On the page the product they actually make travels down a conveyor, and each station visibly does its work on it: a bottle is rinsed, filled, capped, labeled and packed.

You bring the judgment of a Lean Six Sigma Master Black Belt: getting the steps right, separating measured facts from guesses, reading the numbers the way a sensei would, and saying what the map cannot tell them. The script does the arithmetic.

## Workflow

### 1. Collect the process

You need four things. Ask for whatever is missing, in one message:

- **What they make.** The product decides what the page draws.
- **The steps in flow order**, each with a cycle time per unit and what the step does to the product.
- **Customer demand** in units per day.
- **Available working time** per day (shifts minus breaks).

These improve the map when the person has them. Do not block on them:

- **Who does each step.** In small operations one person often covers several steps, and that person is usually the real bottleneck. Always ask.
- Inventory waiting before each step, and finished goods
- Number of machines per step
- Uptime, changeover time
- Whether each step adds value in the customer's eyes
- Supplier and customer names

If the person gives a photo, a spreadsheet or notes instead of a clean list, read it and extract the same fields. Show them the list of steps you understood before building, when anything was ambiguous.

### 2. Mark where each number came from

Lean decisions made on invented numbers do damage. Follow these rules without exception:

- Never present a guess as a measurement. If the person did not give a number and you supply one, set that step's `source` to `"estimated"` and add a line to `assumptions`.
- Set `data_status` to `"measured"` only when the person says the numbers come from observation or a system. Use `"mixed"` when some do. Use `"estimated"` otherwise. The page shows this as a visible tag.
- Put everything you could not determine into `open_questions`. These are the questions for the gemba walk.
- Use invented or anonymized data for anything that will be shared publicly. Do not publish a real company's process data.

### 3. Write the process file

Write `process.json` following `references/process-schema.md`. `examples/bottling-line.json` is a complete working example. Set `"lang": "es"` for a Spanish page.

**Choose the product.** Set `product.shape` to the closest of: `bottle`, `jar`, `can`, `box`, `bag`, `part`, `document`. Use `part` for manufactured components and assemblies, `document` for office and service flows (orders, claims, invoices), `box` for parcels and cartons. Set the colors when the person's product has obvious ones.

**Choose each step's action.** Set `action` to what the step physically does: `rinse`, `fill`, `cap`, `label`, `inspect`, `pack`, `press`, `cut`, `weld`, `paint`, `heat`, `mix`, `assemble`, `test`, `manual`, or `work` when nothing fits. The action decides the machine drawn and how the product changes: `fill` fills it, `cap` closes it, `label` marks it, `paint` colors it, `assemble` and `weld` add a component, `pack` puts it in a case. Pick by what happens to the product, not by the step's name: "Seaming" a can is `cap`, "Coding" a date is `label`, "Curing" is `heat`, "Kitting" is `assemble`, a review step in an office is `inspect`, a signature is `cap`, a stamp is `label`. Use `manual` for bench work done by hand.

**People.** When one person covers several steps, give those steps the same `worker` name. Use `operators` only for steps with their own dedicated people.

Convert every time to seconds per unit before writing it. If a step processes batches, divide the batch time by the batch size and note that in `assumptions`.

### 4. Build the page

```
python scripts/build_vsm.py process.json -o living-vsm.html
```

The script validates the file, computes the numbers, writes the page and prints the numbers as JSON. If it prints an error, fix the process file and run it again. It needs only Python 3, no packages.

### 5. Write the Black Belt review, then build again

Read `metrics.diagnostics` in the script's output and follow `references/black-belt-review.md`. Write 3 to 5 findings into the process file as `review`, then run the build again. The page shows them behind the "Black Belt review" button.

This step is the difference between a drawing and a diagnosis. Do not skip it. Every number in a finding must come from the script's output.

### 6. Report

Deliver the HTML file, then give a short report. Take every number from the script's JSON output. Do not recompute or round differently.

1. **The headline.** Takt time, lead time, value-added time and flow efficiency.
2. **The bottleneck.** Read `constraint` in the output. It is either a step or a shared worker. Give its effective cycle time against takt, the line capacity per day, and whether the line can meet demand.
3. **The two findings that matter most** from your review, each with its gemba check.
4. **What you assumed**, and the open questions. If `inventory_counted` is false, say that lead time covers touch time only and flow efficiency cannot be judged until queues are counted.
5. **One sentence of honesty**: this is a first draft to challenge at the gemba, not a time study.

Keep it under 250 words unless asked for more. Do not recommend solutions the data cannot support. Naming the bottleneck is supported. Claiming a percentage improvement is not.

## How the numbers work

- **Takt** = available time / demand.
- **Effective cycle of a step** = cycle time / uptime / machines.
- **Effective cycle of a shared worker** = the sum of their steps' cycle times / head count. One person who fills (68 s), crimps (32 s) and inspects (18 s) needs 118 s per unit, even though no single step is that slow.
- **The bottleneck** is the step or worker with the longest effective cycle. If it exceeds takt, the line cannot meet demand.
- **Wait before a step** = inventory × takt. This is how long that inventory lasts at the demand rate.
- **Lead time** = all waits + all cycle times + finished-goods wait.
- **Flow efficiency** = value-added time / lead time.

## What the page shows

- The product itself on a conveyor, changing as it moves: empty, filled, capped, labeled, packed into a case.
- Each step as a machine that visibly does its work while a unit is in it, with a status light. Operators stand at their station and work with their hands. A shared worker walks between the steps they cover.
- The bottleneck with a pulsing ring, amber if it still meets takt and red if it does not. When the bottleneck is a shared worker, every step that worker covers gets the ring.
- Inventory as product standing on accumulation tables between stations, with crates behind for overflow and live counts. Queues grow in front of the bottleneck over time.
- Headline numbers on top, the classic lead-time ladder at the bottom, and a data box when a station is clicked. For a bottleneck that cannot meet takt, the box says what it would need.
- Buttons: speed (1×, 8×, 60×), a Demand what-if at 1.5× and 2×, Reset, View, Assumptions, and Black Belt review.
- When no inventory was given, the page labels lead time as touch time only and withholds flow efficiency.

## Limits to state when relevant

- The simulation is deterministic push flow. It does not model batches, changeovers, shift patterns, rework loops or variation.
- Shared workers switch steps instantly. Walking time and the layout are not modeled.
- The line is drawn straight and the machines are illustrative. It is a map of the flow, not a drawing of the plant.
- One product family per map. Up to 14 steps; group minor steps together.
- The page loads its 3D engine from a public CDN, so the first open needs an internet connection.

## Going further

When the person asks for a photoreal still, the real plant layout, richer materials or a current-to-future-state reveal, read `references/going-further.md`. The page runs on the current three.js release, so those tools work with it.
