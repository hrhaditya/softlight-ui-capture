import argparse
import json
from pathlib import Path

from dotenv import load_dotenv

from agent.workflow_runner import WorkflowRunner

load_dotenv()


def load_task_configs(path: str):
    with open(path, "r", encoding="utf-8") as fp:
        data = json.load(fp)
    if isinstance(data, dict):
        return data.get("tasks", [])
    return data


def main():
    parser = argparse.ArgumentParser(description="Softlight UI State Capture Agent")
    parser.add_argument("--tasks", default="tasks/examples.json", help="Path to task config JSON.")
    parser.add_argument(
        "--task-id",
        default=None,
        help="Optional specific task id to run. If omitted, all tasks will run sequentially.",
    )
    parser.add_argument(
        "--dataset-dir",
        default="datasets",
        help="Directory where dataset artifacts will be saved.",
    )

    args = parser.parse_args()
    tasks = load_task_configs(args.tasks)

    if args.task_id:
        tasks = [t for t in tasks if t.get("id") == args.task_id]
        if not tasks:
            raise SystemExit(f"No task found with id '{args.task_id}'")

    runner = WorkflowRunner(datasets_dir=args.dataset_dir)

    for task_config in tasks:
        print(f"\n=== Running task: {task_config.get('id') or task_config.get('task')} ===")
        result = runner.run(task_config)
        run_file = Path(result["dataset_dir"]) / "run.json"
        print(f"Saved run: {run_file}")


if __name__ == "__main__":
    main()
