# Michigan Stadium  /  Kickoff

Open **Michigan Stadium - Kickoff.blend**. The three lighting presets are native Blender scenes. The original Michigan Stadium camera tour is still available as its own scene.

## Explore

1. Choose **12:00 PM**, **3:30 PM**, or **7:30 PM** from the Scene selector at the top right of Blender. All three start at the west rim.
2. Press **Z** in the viewport and choose **Rendered** to see the lighting, or use **F12** for a full render. Solid mode favors fast editing and playback.
3. In **Scene Properties → Camera**, select **08 Turf** to see the rubber infill or **09 Wind** to see the flags. With the pointer in the viewport, use Numpad 0 to return to camera view if needed.
4. Press **Space** to play or pause. The flags and goalpost ribbons loop in 240 frames at 24 fps. Use Solid mode for smoother playback. The same breeze runs at every kickoff.

## Lighting references

The empty bowl uses autumn lighting inspired by historical photos. The angles are approximate for Ann Arbor on the game dates. Weather and photograph capture times can differ from scheduled kickoff. No crowds, players, or action from those games have been added.

- **Noon** — Ohio State, November 25, 2023. The south video board casts its shadow across the end zone. [Aerial photograph](https://michiganskymedia.com/product/timeout) · [U-M game notes](https://mgoblue.com/news/2023/11/20/football-michigan-monday-game-12-vs-ohio-state)
- **3:30 p.m.** — Oregon, November 2, 2024. Low southwest sunlight, western seating in shade and early roof lighting. [Photos, pp. 24–26](https://static1.squarespace.com/static/646cba4c5bdf32562a32a6b6/t/672cb5d6c8c2b546af4c2205/1730983391432/Oregon-MichiganwithCover.pdf#page=24) · [U-M game notes](https://mgoblue.com/news/2024/10/28/football-michigan-monday-game-9-vs-oregon) · [Additional afternoon reference, USC](https://michiganskymedia.com/product/stripes)
- **7:30 p.m.** — Michigan State, October 29, 2022. Blue twilight, white stadium lighting, blue video board spill and warm arcade lamps. [Twilight photograph](https://michiganskymedia.com/product/night-game) · [Overhead photograph](https://michiganskymedia.com/product/the-money-shot) · [U-M game notes](https://mgoblue.com/news/2022/10/24/football-michigan-monday-game-8-vs-michigan-state)

## Editing

The field's node group layers fine strands and individually varied rubber crumbs over the green panels and colored inlays. In camera 08, real blade and pellet meshes appear within one meter of the west edge of the midfield Block M. The macro detail follows the active scene camera, so simply orbiting the viewport will leave it hidden if the active camera is distant.

The 16 flags and 4 goalpost streamers use animated shape keys. The three kickoff scenes share the stadium geometry and wind motion. The lights, skies and scoreboard clock displays are specific to each scene. No add-on, external cache or automatic Python execution is required to play the scene.

To rebuild from the first version, open Michigan Stadium.blend in Blender 5.3 and run Source/kickoff.py once as a Blender Python file. Keep turf.py, infill.py and wind.py alongside it. Save the result under a new name.
