# Dataset Output Structure

Running `python main.py` (or selecting a specific task via `--task-id`) writes
captured UI states to `datasets/<task_slug__timestamp>/`.

Each run directory contains:

- `run.json` — high-level metadata (task description, steps, URLs).
- `steps/step_XX.png` — screenshot for each state (finish/error frames get suffixes).

Every step in `run.json` also includes:

- `action` — planner decision that led to the state.
- `ui_summary` — DOM snapshot used for planning.
- `url` / `title` — what the browser displayed (important for non-URL states).
- `status` — `success`, `error`, or `finished`.

You can bundle 3-5 of these run folders (across one or two apps) into the final
Softlight submission dataset. Include a short blurb per folder describing the
task that was captured and link to the corresponding Loom recording.

