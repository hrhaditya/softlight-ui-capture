# Softlight UI Capture Agent

Agent B automates live SaaS workflows, captures each meaningful UI state
(including non-URL modals), and produces a dataset suitable for Softlight's
take-home submission. The system couples Playwright navigation, an
OpenAI-powered planner, and automatic screenshot/metadata recording.

## Features

- **Generalizable planner** — app-specific hints are injected at runtime, so the
  LLM can operate across Asana, Notion, etc.
- **Stateful browser profiles** — point to Chrome user data directories to reuse
  authenticated sessions without storing raw credentials.
- **Structured dataset export** — every step records screenshots, DOM summaries,
  URLs/titles, and planner reasoning for downstream review.
- **Task config driven** — define 3-5 workflows in `tasks/examples.json`
  (or your own file) without touching the core code.

## Setup

```bash
python -m venv .venv
.venv\Scripts\activate   # PowerShell
pip install -r requirements.txt
playwright install
```

Create a `.env` file with:

```
OPENAI_API_KEY=sk-...
```

### Authenticated sessions

1. Launch Chrome manually and sign in to each target app.
2. Copy the Chrome user data directory into this repo (examples already exist:
   `chrome_user_data` for Notion, `chrome_user_data_asana` for Asana).
3. Reference the directory via `user_data_dir` in your task config.

You can also run `login_and_save_cookies.py` if you prefer cookie-based auth.

## Running workflows

```
python main.py --tasks tasks/examples.json
# or
python main.py --task-id notion_database_filter
```

Artifacts land in `datasets/<app__task__timestamp>/run.json` with screenshots in
the `steps/` subfolder. Inspect `datasets/README.md` for the exact schema.

## Creating the submission dataset

1. Define 3-5 tasks across 1-2 apps (update `tasks/examples.json` or create a
   new config file).
2. Run each task; verify the screenshots cover the required states (board/filter
   panels, modals, etc.).
3. Copy the resulting folders into a shareable location and write a short blurb
   per task describing what was captured.
4. Record a Loom showing one workflow end-to-end plus a quick code walkthrough.
5. Email Rohan your repo link, dataset, and Loom.

## Extending to more apps

- Add a new entry to your task config with `app_context` metadata (hints,
  reusable selectors, extra rules).
- If a product requires special post-processing (like Asana's shadow inputs),
  extend the logic in `agent/planner.py`.
- Consider adding app-specific login/bootstrap steps by subclassing
  `BrowserController` or by seeding `previous_steps` with known actions.

## Repository layout

- `agent/controller.py` — Playwright wrapper with session/screenshot helpers.
- `agent/planner.py` — OpenAI planner + app-context prompt injection.
- `agent/workflow_runner.py` — orchestrates actions, captures dataset artifacts.
- `tasks/examples.json` — sample tasks covering Asana + Notion flows.
- `datasets/` — output directory & schema docs.

