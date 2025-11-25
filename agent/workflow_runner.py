import json
import os
from pathlib import Path
from datetime import datetime

from agent.controller import BrowserController
from agent.planner import plan_next_action

class WorkflowRunner:
    def __init__(self, datasets_dir: str = "datasets"):
        self.datasets_dir = datasets_dir

    def _mk_dataset_dir(self, task_id: str):
        ts = datetime.now().strftime("%Y%m%d_%H%M%S")
        path = Path(self.datasets_dir) / task_id / ts
        path.mkdir(parents=True, exist_ok=True)
        return path

    def run(self, task_config: dict):
        task_id = task_config.get("id") or "task"
        dataset_dir = self._mk_dataset_dir(task_id)

        headless = bool(task_config.get("headless", False))
        user_data_dir = task_config.get("user_data_dir")
        slow_mo = task_config.get("slow_mo")
        start_url = task_config.get("start_url")
        max_steps = int(task_config.get("max_steps", 12))
        app_context = task_config.get("app_context", {})
        task_text = task_config.get("task") or ""

        controller = BrowserController(
            headless=headless,
            user_data_dir=user_data_dir,
            slow_mo=slow_mo
        )

        if start_url:
            controller.goto(start_url)

        steps = []
        for step_index in range(max_steps):
            # Summary BEFORE action (helps model choose)
            ui_summary = controller.extract_ui_summary()

            action = plan_next_action(
                task=task_text,
                ui_summary=ui_summary,
                step_index=step_index,
                previous_steps=steps,
                app_context=app_context,
            )
            action_type = action.get("action_type", "finish")
            selector = action.get("selector", "")
            steps.append(action)

            # Save a before screenshot every step
            shot_before = str((Path(dataset_dir) / f"step_{step_index:02d}.png").resolve())
            controller.capture_screenshot(shot_before)

            # ---- Execute with modal/overlay detection
            try:
                if action_type == "click":
                    controller.click(selector)
                    # Wait a bit for overlays/panels/animations
                    controller.page.wait_for_timeout(1500)

                    # Detect non-URL state (modal, drawers, right pane, etc.)
                    try:
                        modal = controller.page.query_selector(
                            "[role='dialog'], .modal, [data-radix-dialog-content], "
                            "[aria-label='Details'], [data-test-id='right-pane'], "
                            "[data-testid='right-pane']"
                        )
                        if modal:
                            print("[Modal Detected] Non-URL state captured!")
                    except:
                        pass

                elif action_type == "type":
                    controller.type(selector, action.get("text", ""))
                elif action_type == "press_key":
                    controller.press_key(action.get("key", ""))
                elif action_type == "finish":
                    break
                else:
                    print(f"[Runner] Unknown action: {action_type}")
            except Exception as exc:
                print(f"[Retry] Primary action failed: {exc}")

            # Save AFTER screenshot
            shot_after = str((Path(dataset_dir) / f"step_{step_index:02d}_after.png").resolve())
            controller.capture_screenshot(shot_after)

            # Simple early-stop if page hasn't changed for a while could be added here

        # Final screenshot
        controller.capture_screenshot(str(Path(dataset_dir) / "final.png"))

        # Persist run metadata
        run_json = {
            "task_id": task_id,
            "task": task_text,
            "start_url": start_url,
            "steps": steps,
            "dataset_dir": str(dataset_dir),
            "finished": True,
        }
        with open(Path(dataset_dir) / "run.json", "w", encoding="utf-8") as fp:
            json.dump(run_json, fp, indent=2)

        controller.close()
        print(f"✅ Run complete: {len(steps)} steps, saved in {dataset_dir}")
        return run_json
