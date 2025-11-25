class StateTracker:
    def __init__(self):
        self.steps = []

    def record_step(self, description: str, screenshot_path: str, action=None):
        self.steps.append({
            "index": len(self.steps) + 1,
            "description": description,
            "screenshot": screenshot_path,
            "action": action
        })
