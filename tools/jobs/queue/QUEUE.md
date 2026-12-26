# Queue for the test station (job E)

Work from the top. An entry is done when its report is on `claude/laptop-reports` in `station/<name>.md`. New entries are added here at the end.

1. `online`: the branch as it is at the moment (no patch). All tests. This is the yardstick for the others.
2. `orders2`: `01_ui15.patch`, then `02_orders2.patch` on commit e3862c6. All tests, and `node tools/tests/people.mjs` three times.
3. `lachit`: branch `claude/build-lachit` as it is. Its own battles on Easy, Standard and Hard, six seeds each: the good plan and no orders at all.
4. `rudrama`: branch `claude/build-rudrama`, the same.
5. `chola`: branch `claude/build-chola`, the same.
