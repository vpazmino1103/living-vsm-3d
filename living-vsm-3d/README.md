# Living VSM 3D

A Claude skill that turns a plain-English process description into a 3D living value stream map: one HTML page you can rotate, click and share.

Built by COPEX. Free and open source.

## What you get

- Your product on a conveyor, changing as it moves: a bottle is rinsed, filled, capped, labeled and packed into a case
- Machines that visibly do their work, operators who work with their hands, and inventory standing between stations
- Takt time, lead time, value-added time and flow efficiency
- The bottleneck marked, with what it would need in order to meet takt. In a small shop where one person covers several steps, it finds the person who is the bottleneck, not just the slowest step
- A what-if button to see what happens at 1.5× and 2× demand
- A Black Belt review: three to five findings read from the numbers, each ending in something to check at the gemba
- The classic lead-time ladder
- A visible tag saying whether the data is measured or estimated

It draws bottles, jars, cans, boxes, bags, manufactured parts and documents, and sixteen kinds of work, from filling and welding to hand assembly and office review.

## Install

Copy the `living-vsm-3d` folder into your Claude skills folder (`~/.claude/skills/` for Claude Code), or upload the `.skill` file in the Claude app.

## Use

Tell Claude about your process:

> Make a living VSM of my line. We bottle hot sauce and need 9,000 bottles a day in one 7.5-hour shift. Steps: rinse 2.2 s, fill 2.6 s, cap 2.4 s, label 3.1 s, inspect 1.8 s, pack 2.5 s. About 2,400 bottles usually wait before the labeler.

Or run the example yourself:

```
python scripts/build_vsm.py examples/bottling-line.json -o line.html
```

## Limits

This is a first draft to challenge at the gemba, not a time study. The simulation is simple push flow. It does not model batches, changeovers, shifts, rework, walking time or variation. The line is drawn straight and the machines are illustrative, so it shows the flow and not your plant layout.

---

## En español

Una skill de Claude que convierte la descripción de un proceso en un mapa de flujo de valor 3D con movimiento: una sola página HTML que puedes rotar, explorar y compartir.

Dile a Claude qué fabricas y cómo es tu proceso (pasos, tiempos de ciclo, demanda diaria y tiempo disponible) y pide el mapa en español. La página muestra tu producto avanzando por la línea, el trabajo de cada estación, takt, lead time, eficiencia de flujo, el cuello de botella y una revisión Black Belt con qué verificar en el gemba.

Es un borrador para discutir en el gemba, no un estudio de tiempos.
