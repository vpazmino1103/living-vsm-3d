# Process file format

One JSON object. Times are in seconds unless the field name says otherwise.

## Top level

| Field | Required | Meaning |
| --- | --- | --- |
| `title` | yes | Name shown on the page. |
| `demand.units_per_day` | yes | Customer demand per working day. |
| `demand.available_time_s_per_day` | yes | Working seconds per day, breaks removed. 7.5 hours = 27000. |
| `steps` | yes | List of steps in flow order. 1 to 14. |
| `unit` | no | What flows: "bottle", "order", "invoice". Default "unit". |
| `product` | no | What the page draws. See below. Default `{"shape": "part"}`. |
| `review` | no | The Black Belt review: 1 to 6 findings, each with `title`, `evidence`, `check` and optional `meaning`. See `black-belt-review.md`. |
| `lang` | no | `"en"` (default) or `"es"`. |
| `data_status` | no | `"estimated"` (default), `"measured"` or `"mixed"`. Shown as a tag on the page. |
| `supplier`, `customer` | no | Names for the two ends of the stream. |
| `finished_goods_inventory` | no | Units waiting after the last step. Default 0. |
| `workers` | no | Head count per shared worker name, such as `{"Filling": 1, "Packing": 2}`. A name left out counts as 1. |
| `assumptions` | no | List of sentences. Everything you assumed. |
| `open_questions` | no | List of sentences. What to check at the gemba. |

## Each step

| Field | Required | Meaning |
| --- | --- | --- |
| `name` | yes | Short name, one to three words. |
| `cycle_time_s` | yes | Seconds per unit at this step. |
| `action` | no | What the step does to the product. One of the actions below. Default `work`. |
| `machines` | no | Parallel machines or workplaces doing this step. Default 1. For hand work done by several people side by side, set this to the number of workplaces. |
| `worker` | no | Name of the person or team doing this step. Give several steps the same name when the same person covers them. The step then waits until that person is free. |
| `operators` | no | Dedicated people at this step. Default 0. Up to 4 are drawn. Ignored when `worker` is set. |
| `uptime_pct` | no | Percent of time the step is able to run. Default 100. |
| `changeover_min` | no | Changeover time in minutes. Shown in the data box, not simulated. |
| `inventory_before` | no | Units waiting in front of this step. Default 0. |
| `value_added` | no | `false` for steps the customer would not pay for, such as inspection. Default `true`. |
| `source` | no | `"measured"` or `"estimated"` for this step's numbers. |
| `note` | no | One sentence shown in the step's data box. |

## Product

| Field | Meaning |
| --- | --- |
| `shape` | `bottle`, `jar`, `can`, `box`, `bag`, `part` or `document`. |
| `color` | Color of the product itself, such as the glass. `"#8FBF8A"`. |
| `liquid_color` | Color of the contents, for bottles and jars. |
| `cap_color` | Color of the cap, lid or seal. |
| `label_color` | Color of the label, sticker or stamp. |
| `paint_color` | Color applied by a `paint` step. |

All colors are optional and take sensible defaults.

## Actions

| Action | Machine drawn | What happens to the product |
| --- | --- | --- |
| `rinse` | Spray arch | Nothing visible |
| `fill` | Tank and nozzle | Fills with liquid (bottle, jar) |
| `cap` | Capping head | Gets its cap, lid, seal or signature |
| `label` | Labeler with reel | Gets its label, sticker or stamp |
| `inspect` | Camera arch with scan beam | Nothing |
| `pack` | Case packer | Goes into a case; cases travel from here on |
| `press` | Press with ram | Nothing |
| `cut` | Saw | Nothing |
| `weld` | Welding arm with arc | Gains a component |
| `paint` | Spray gun | Changes color |
| `heat` | Oven tunnel | Nothing |
| `mix` | Tank with agitator | Nothing |
| `assemble` | Robot arm | Gains a component (up to three) |
| `test` | Test stand with screen | Nothing |
| `manual` | Workbench with tools | Nothing; the operators do the work |
| `work` | Generic head | Nothing |

## Minimal example

```json
{
  "title": "Order fulfillment",
  "unit": "order",
  "product": {"shape": "bottle"},
  "demand": {"units_per_day": 300, "available_time_s_per_day": 28800},
  "steps": [
    {"name": "Pick", "action": "manual", "cycle_time_s": 34, "operators": 1, "inventory_before": 12},
    {"name": "Fill", "action": "fill", "cycle_time_s": 68, "operators": 1, "inventory_before": 20},
    {"name": "Pack", "action": "pack", "cycle_time_s": 48, "operators": 1, "inventory_before": 6}
  ]
}
```

## Unit conversions

- Minutes to seconds: × 60. Hours: × 3600.
- A batch step: batch time / batch size = seconds per unit. Record the batch size in `assumptions`.
- Inventory given in days: days × `units_per_day` = units.
- Demand given per week or month: divide by working days in that period.
