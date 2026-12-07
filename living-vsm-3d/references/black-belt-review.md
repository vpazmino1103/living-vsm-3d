# The Black Belt review

The map shows the flow. The review says what a Master Black Belt would see in it. You write the review after the first build, from the `diagnostics` block the script prints, then add it to the process file and build again. It appears on the page behind the "Black Belt review" button.

## How a Master Black Belt reads a value stream

Work through these questions in order. Each one maps to numbers in `metrics.diagnostics`. Skip a question when its numbers show nothing worth saying.

1. **Can the line meet demand, and what exactly stops it?**
   Read `constraint`, `capacity_gap_units_per_day` and `constraint_needs`. Say what the constraint would need in order to meet takt: a shorter cycle, better uptime, or both. If `uptime_alone_is_enough` is false, say plainly that fixing stops will not be enough. Mention `overtime_min_per_day_to_close_gap` as what the gap costs today. Treat a second machine or an extra person as the last option, never the first.

2. **How sure is the bottleneck?**
   Read `next_constraint.margin_pct`. A margin under about 10% on estimated data means the bottleneck is not established: say so, and make measuring both candidates the first check. A large margin on measured data is solid.

3. **What happens after the constraint is fixed?**
   `next_constraint` is where the bottleneck moves. If its `load_pct` is above about 90%, warn that a fix at the constraint buys little unless the next one is handled too.

4. **Where is the inventory, and what is it hiding?**
   Read `waits_ranked` and `inventory_position`. Inventory in front of the constraint is overproduction by the steps upstream (`steps_faster_than_constraint_upstream`). Inventory after it, and finished goods, is usually protection against an unreliable line. If there is a capacity gap, `days_until_finished_goods_run_out` says how long the stock can hide it.

5. **What should be left alone?**
   Steps with high `idle_pct` are not problems. Improving a non-constraint adds nothing to output. Say this when someone is likely to want to speed up a step that is merely visible or annoying.

6. **Is there time to change over?**
   For steps with a changeover, read `changeovers_possible_per_day` and `units_lost_per_changeover`. Zero possible changeovers at the constraint forces long runs and large batches.

7. **Are the people balanced?** (only when steps share workers)
   Read `shared_labor` and each worker's `load_pct`. One overloaded person next to two lightly loaded ones is a balance problem, not a headcount problem.

8. **What must be measured first?**
   Read `data`. On estimated data, the first check is always to time the constraint: 30 cycles with a stopwatch, and every stop for one shift.

## How to write each finding

Write 3 to 5 findings, most important first. Each has four fields:

- `title`: the conclusion in one line, in plain words. "The labeler cannot meet takt, and better uptime alone will not fix it."
- `evidence`: two or three sentences of numbers, every one taken from the script's output. Name the step.
- `meaning`: one or two sentences on why it matters to the business. Optional, but usually worth having.
- `check`: what to go and see, count or time at the gemba to confirm or kill the finding. Concrete and doable in a shift.

## Rules

- **Every number comes from the script.** Do not compute new ones, and do not round differently from the output.
- **No savings, no percentages of improvement, no ROI.** The data does not support them.
- **No solutions before causes.** "Add a labeler" and "implement SMED" are solutions. "Find out why the labeler stops" is the next step. You may name a method as a candidate once its trigger is clear.
- **Sequence matters.** Stabilize before improving, improve before automating. A constraint that stops 10% of the time should be made reliable before anyone speeds it up.
- **Say when the data is too weak.** If the bottleneck margin is thin or queues were not counted, the honest finding is "we do not know yet, and here is what to measure".
- **Write for a plant manager.** Plain words, short sentences, no jargon without its meaning. A sensei asks questions; end each finding with what to look at, not with an order.
- Write the review in the page's language (`lang`).

## Example

```json
"review": [
  {
    "title": "The labeler cannot meet takt, and better uptime alone will not fix it",
    "evidence": "Label needs 3.4 s per bottle against a takt of 3.0 s. That caps the line at 7,838 bottles a day against a demand of 9,000. Even at 100% uptime its 3.1 s cycle is above takt.",
    "meaning": "Closing the gap takes a 2.7 s cycle at today's uptime, or about 67 minutes of overtime every day.",
    "check": "Time 30 labeler cycles. Log every stop for one shift with its cause and duration."
  }
]
```
