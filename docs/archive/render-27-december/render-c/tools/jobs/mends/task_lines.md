# task_lines.patch

Base: a65a7d3e (Version 70) + no_end.patch. Run `python3 tools/stamp.py` afterwards (new file js/missions/first_line.js).

- The first line of the panel is a short command of what to do now (js/missions/first_line.js; js/ui.js puts it on top).
- Marks for places the words name: narmada passes, khatoli banner, bayana roads, gogunda roads, uncle villages, umberkhind barrier, pool and way back.
- Names on the small map no longer lie over each other, and have more places to sit (js/render.js).
- A spoken line is not said again within 40 seconds (js/missions/kit.js say). No text of a line changed.
- Mahoba: "Home to the west" no longer says "60 of 24".

Checked: all 69 battles in the page at 1366x768 (contact sheets in render-out/tasks/): no page error, no text out of the panel,
no line spoken twice within 30 s. campaign, fought_states and village_points pass. played (1 fault) and mended (8 faults)
fail the same way without this patch, on the base.
The sheets were shot along one practice match on standard: states that match did not reach were not looked at.
