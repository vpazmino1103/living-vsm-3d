# Living VSM 3D

**A free Claude skill that turns a plain-English process description into a 3D living value stream map.**

![Living VSM 3D demo](media/living-vsm-3d-demo.gif)

**[Open the live demo](https://vpazmino1103.github.io/living-vsm-3d/demo/)** · an example bottling line with invented data

Describe your process to Claude: the steps, their cycle times, what you make, daily demand and working hours. You get one HTML page you can open in any browser, rotate, click and share.

## What you get

- **Your product moving through the work.** A bottle is rinsed, filled, capped, labeled and packed into a case, live, on a conveyor
- **Machines and people that work.** Each station does its job while a unit is in it. Operators work with their hands. A person who covers several steps walks between them
- **The numbers that matter.** Takt time, lead time, value-added time, flow efficiency and the classic lead-time ladder
- **The bottleneck, marked.** Including what it would need in order to meet takt. In a small shop where one person covers several steps, it finds the person who is the bottleneck, not just the slowest step
- **A demand what-if.** See what happens at 1.5× and 2× demand
- **A Black Belt review.** Three to five findings read from the numbers the way a Master Black Belt would, each ending in something to check at the gemba
- **Honesty built in.** A visible tag says whether the data is measured or estimated

It draws bottles, jars, cans, boxes, bags, manufactured parts and documents, and sixteen kinds of work, from filling and welding to hand assembly and office review. English and Spanish.

## Install

**Claude app:** download [`living-vsm-3d.skill`](living-vsm-3d.skill) and add it as a skill, if your plan and organization allow skills.

**Claude Code:** copy the [`living-vsm-3d`](living-vsm-3d) folder into `~/.claude/skills/`.

## Use

Tell Claude about your process:

> Make a living VSM of my line. We bottle hot sauce and need 9,000 bottles a day in one 7.5-hour shift. Steps: rinse 2.2 s, fill 2.6 s, cap 2.4 s, label 3.1 s, inspect 1.8 s, pack 2.5 s. About 2,400 bottles usually wait before the labeler.

Or build the example yourself with Python 3, no packages needed:

```
python living-vsm-3d/scripts/build_vsm.py living-vsm-3d/examples/bottling-line.json -o line.html
```

## Limits

This is a first draft to challenge at the gemba, not a time study.

- The simulation is simple push flow. It does not model batches, changeovers, shifts, rework, walking time or variation.
- The line is drawn straight and the machines are illustrative. It shows the flow, not your plant layout.
- Use public or invented data when you share a map. Ask before publishing a company's process data.
- The page loads its 3D engine (the current three.js release) from a public CDN, so the first open needs an internet connection.

## Going further

The page runs on the current three.js release, so newer free tools plug into it: a photoreal still with three-gpu-pathtracer, the real plant layout with openPlan3D or That Open Engine, and TSL materials. See [`going-further.md`](living-vsm-3d/references/going-further.md).

## En español

Una skill gratuita de Claude que convierte la descripción de un proceso en un mapa de flujo de valor 3D con movimiento. Dile a Claude qué fabricas y cómo es tu proceso (pasos, tiempos de ciclo, demanda diaria y tiempo disponible) y pide el mapa en español. La página muestra tu producto avanzando por la línea, el trabajo de cada estación, takt, lead time, eficiencia de flujo, el cuello de botella y una revisión Black Belt con qué verificar en el gemba.

Es un borrador para discutir en el gemba, no un estudio de tiempos.

---

Built by **Victor Pazmiño**, Lean Six Sigma Master Black Belt, with Claude. Part of **COPEX**, the Chamber of Operational Excellence. MIT license.
