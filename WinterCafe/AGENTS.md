# Winter Café

Build a browser-based ambience experience. People walk into a snowy European bookstore café, find a favorite seat and leave that view running while reading or studying. The first world has three seats. Keep each seat's camera, prompt, media and mix in one data record so another world can reuse the controller and player.

## Visual direction

Read Cafe-Plan.svg for dimensions, circulation and sightlines. Inspect the revised entrance image for furniture and lighting. The furniture icons on the plan are schematic. Use rectangular walnut tables, slim curved wooden chairs, two upholstered armchairs by the fire, charcoal cabinetry, amber glass pendants, herringbone oak, brass rails and green reading lamps. A clear central aisle frames a glowing limestone fireplace. Outside is blue hour and snow. Any older seat views are mood references only.

Use metres, Y up, origin at the ground-floor center, north toward negative Z. Interior 14 m east-west × 12 m north-south, 7 m high. The full-width rear gallery starts at Z = −2 m and extends to −6 m at elevation 3.3 m. Keep the remaining hall double height. Stairs ascend north along the east wall. Bar on west wall. Fireplace centered on north wall. Arched glazing and entrance on south. Do not mirror these for a reverse view.

## First playable milestone

Use Vite, TypeScript and Three.js, desktop first. Write the project files here. Preserve the references. Prioritize a real, navigable 3D room with convincing proportions, basic warm lighting and recognizable furniture. Start with simple geometry and reusable components. No backend or paid services.

- A is the standing entrance spawn looking north. Click to explore, WASD to walk, mouse to look, Escape to release. Use collision geometry for walls, tables, bar, gallery rail and stairs. A hidden ramp under visible steps is fine. No flying or walking through furniture.
- B is the southwest window table looking southeast at the snowy street. C is the northwest gallery desk overlooking the room and front windows. D is the hearth armchair looking toward the fire. Give each an accessible approach point separate from its camera.
- Show a discreet sit prompt only in range. E or click sits down with a short fade, hides the HUD and frees the cursor. Use a fixed seated 3D view initially. Escape or Stand returns to the safe approach position. Respect reduced motion.
- Keep the experience local. Do not generate or source music or videos for this milestone. Plan for a looping muted video per seat later, with separate music and ambient tracks. Stop rendering 3D when a video fully covers it. Window emphasizes street sounds, gallery distant chatter, hearth crackling fire. Leave genre and shuffle undecided.

## Verification

Run type checks and a production build. Start a local preview. Test walking from A to B, up the stairs to C, back down to D, sit and stand at each, and check that movement releases on blur. Check camera clipping, return positions and console errors. Capture the four views when possible. Report actual test results, gaps, local URL and restart instructions. Do not deploy.

## Entrance reference

[Download the approved entrance image](https://chatgpt.com/library?file_id=libfile_9a1b2e84ec988191b9aa2dd8fc9dcc92&account_id=personal). Use the local image if provided. If unavailable, proceed using the description above.
