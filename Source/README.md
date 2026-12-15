# Michigan Stadium  |  Ann Arbor

Open **Michigan Stadium.blend** in Blender. This self-contained model was built in Blender 5.3.1 through its MCP bridge. All field markings, lettering, equipment and structures are native geometry. The small section labels use a packed font.

### Explore the stadium

In the Layout workspace, press the left and right arrow keys to switch views. Numpad 0 toggles camera view, or use View → Cameras → Active Camera. Orbit with the middle mouse button. The opening view uses material colors, and F12 renders it in Cycles.

| Frame | View |
| --- | --- |
| 1 | Southwest aerial |
| 2 | West rim, facing the seating Block M |
| 3 | West sideline and team tunnel |
| 4 | Upper rows in the north end |
| 5 | Orthographic site plan with north up |
| 6 | West arcade along Main Street |
| 7 | South aerial looking north |

For animation, remove or unbind the seven camera markers and extend the frame range. To isolate the stadium, hide collections 07 to 09 and the Studio floor object. The extra startup scene is separate from the stadium.

### Model notes

The field is centered at the origin. X points east, Y north and Z up. Units are meters. The playing surface measures 120 yards by 160 feet including the end zones. The stadium is an architectural interpretation of its modern configuration. Field markings, posts, equipment, bleachers, stairs, entry portals, east tunnel, towers and video boards are independently editable. The seating model uses 96 rows around 44 sectors and a cross aisle. Seat markers and club chairs are illustrative. The room layouts, hidden structure, grades, gate locations and landscaping are simplified. The display base ends at the gates. Sponsor graphics are omitted. The scoreboard shows original pregame artwork. Sixteen US flags represent a veterans recognition display.

### References

- [University of Michigan, site plan and elevations](https://umaec.umich.edu/projects/completed-projects/michigan-stadium-renovation-and-expansion-project/design/)
- [Michigan Athletics, overhead field photograph](https://mgoblue.com/news/2023/4/25/michigan-announces-future-football-schedule-agreements)
- [U-M Athletics, video board renderings](https://mgoblue.com/news/2022/10/18/football-athletics-unveils-renderings-of-new-michigan-stadium-scoreboards)
- [Ideal Contracting, scoreboard replacement](https://idealcontracting.com/projects/michigan-stadium-scoreboard-replacement/)
- [KMW Architecture, stadium photographs](https://www.kmwarch.com/university-of-michigan-stadium-big-house)
- [Ann Arbor District Library, aerial photograph](https://aadl.org/node/628839)
- [Michigan Athletics, flag display](https://mgoblue.com/news/2023/9/4/football-michigan-monday-game-2-vs-unlv)

### Rebuild

Source files are optional for editing the saved project. To generate a new scene, run Blender with `--python /absolute/path/to/Source/stadium.py`. The other Python files must stay together in the same folder. The builder leaves the starting scene intact. It uses the macOS Arial Black font when available and Blender's built-in font as a fallback. Save the new file manually after rebuilding.
