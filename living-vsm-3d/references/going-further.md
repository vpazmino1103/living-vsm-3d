# Going further: richer 3D for a living VSM

The page runs on the current three.js release, loaded as an ES module from jsDelivr
(pinned in `assets/template.html`). That keeps the original look and opens the door to
the newer three.js tools below. Use this file only when the person asks for more than
the standard map. Every item is optional, and none is needed for a correct map.

The free projects below were shared in a post by @0x_kern (X, Dec 11 2026). Check
each license before copying code, keep its notice, and say in the report what you used.

| Need | Project | License | Notes |
|---|---|---|---|
| A photoreal still of the line for a report or a post | three-gpu-pathtracer, github.com/gkjohnson/three-gpu-pathtracer | MIT | Render one still from the current camera. Instanced meshes and line helpers may need to be swapped for plain meshes in the still. |
| Procedural materials (steel, wood, concrete floors) | TSL Textures, github.com/boytchev/tsl-textures | MIT | Needs `WebGPURenderer` from `three/webgpu` and TSL node materials. That renderer falls back to WebGL2. Switching renderer is a larger change: test it in a real browser first. |
| The real plant layout instead of a straight line | openPlan3D, github.com/laanlabs/openPlan3D | MIT | Draw the floor plan in 2D, walk it in 3D. Use its plan as the base and place stations on it. |
| A plant that already has a building model (IFC) | That Open Engine, github.com/ThatOpen/engine_components | MIT (web-ifc is MPL-2.0) | Opens IFC building models in the browser on three.js. |
| A layout described in words | Aedifex, github.com/TangSY/aedifex | MIT | Its AI part needs the person's own API key. Never ask for the key in chat. |
| Construction or assembly playback, cutaways | 3D Viz Pro Max skill, github.com/viettranx/3dviz-pro-max | MIT | 223 recipes, including construction playback. Good for a future-state reveal. |
| TSL scenes, lighting, debugging, visual checks | Three.js WebGPU/TSL skill pack, github.com/linegel/threejs-complete-set-of-skill | ISC | 25 skills for WebGPU and TSL. |

## A staged reveal, current state to future state

The post's house went from sketch to massing model to detailed model to built reality
on one page. The same idea fits kaizen work:

1. **Sketch:** stations as outlines only (`EdgesGeometry` lines, no fill).
2. **Current state:** today's map, as built by `build_vsm.py`.
3. **Future state:** a second process file with the improved steps, built the same way.
4. **Built reality:** the future state with materials, light and a photoreal still.

Build each state from its own process file so every number still comes from the script.
Never show a future-state number that the script did not compute.

## Rules that still hold

- Keep the default look unless the person asks for a new one.
- Check any rendering change in a real browser before calling it done.
- Use invented or anonymized data for anything shared publicly.
