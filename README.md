# CFB

A college football game in development, starting at **Michigan Stadium** in Ann Arbor.

![The view from behind the south 25-yard line at Michigan Stadium](docs/field.png)

## See the field

Install Blender 5.3 and Python 3, then run this from the project folder.

```sh
python3 tools/field_view.py
```

The camera faces north from 12 yards behind the offense’s own 25-yard line. The default kickoff is **3:30 p.m.** Choose `--kickoff 12:00` for noon or `--kickoff 19:30` for an evening game. Press **F12** to render the lighting. Use **Save As** to keep a separate copy of this camera setup.

To render a still without opening a window, run `python3 tools/field_view.py --render field.png`. If Blender is outside your system path, pass `--blender` followed by the full path to its executable.

## Watch the flyover

Open [Michigan Stadium - Flyover.blend](Michigan%20Stadium%20-%20Flyover.blend) and press **Space**. Four display jets cross the Block M at frame 121. The three kickoff scenes include animated flags, a cheering crowd and embedded stereo sound. Select **Crowd • Attendance & Cheering** and open the **Fans** modifier to change attendance or turn off cheering.

![Slow-motion replay of the midfield pass](GameDay/Previews/Midfield%20Pass.gif)

## Build on the venue

[game.json](game.json) selects the opening venue and kickoff. Each stadium entry maps local times to Blender scenes and specifies the boundary and hash mark positions in meters. Midfield is the origin. Positive X points east, Y north and Z up.

| Resource | Purpose |
| --- | --- |
| [Field view](tools/field_view.py) | Creates a separate camera scene without the pregame cuts or flyover audio |
| [Field geometry](Source/field.py) | Defines turf, markings, pylons and goalposts |
| [Stadium construction](Source/README.md) | Documents the original stadium model, dimensions and references |
| [Kickoff lighting](Source/Kickoff.md) | Documents the lighting studies used for the three presets |
| [Audio sources](Source/Foley.md) | Credits the crowd and jet recordings |

The Blender file is the editable art source. The earlier stadium and kickoff files mentioned in the construction notes are local milestones. The project currently covers the venue, camera and pregame presentation. The game engine, players, controls and football simulation are still open.
