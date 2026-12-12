# The whole contract between an instruction and a plan lives here.
# A plan is {"steps": [step, ...]} with 1 to 3 steps. Each step is an
# action name plus exactly the args listed for it below, nothing extra.
# String args must not be empty or only whitespace, and a list arg must
# hold at least one non-empty string. An empty arg names nothing to do,
# so it is not a valid plan.

ACTIONS = {
    "open_app": {"app": str},
    "close_app": {"app": str},
    "search_web": {"query": str},
    "open_url": {"url": str},
    "click": {"target": str},
    "type_text": {"text": str},
    "press_key": {"key": str},
    "hotkey": {"keys": list},
    "scroll": {"direction": str},
    "create_file": {"path": str},
    "create_folder": {"path": str},
    "rename_file": {"from": str, "to": str},
    "take_screenshot": {},
    "get_time": {},
    "get_date": {},
}

SCROLL_DIRECTIONS = ("up", "down", "left", "right")


def check_plan(plan):
    """Returns None if the plan is fine, otherwise a short string saying what is wrong."""
    if not isinstance(plan, dict):
        return "plan is not an object"
    steps = plan.get("steps")
    if not isinstance(steps, list) or not 1 <= len(steps) <= 3:
        return "steps must be a list of 1 to 3 steps"
    for step in steps:
        if not isinstance(step, dict):
            return "a step is not an object"
        action = step.get("action")
        if action not in ACTIONS:
            return "unknown action: %r" % (action,)
        spec = ACTIONS[action]
        for arg, kind in spec.items():
            if arg not in step:
                return "%s is missing %s" % (action, arg)
            value = step[arg]
            if kind is list:
                if (
                    not isinstance(value, list)
                    or not value
                    or not all(isinstance(x, str) and x.strip() for x in value)
                ):
                    return "%s.%s must be a non-empty list of non-empty strings" % (action, arg)
            elif not isinstance(value, kind):
                return "%s.%s must be a %s" % (action, arg, kind.__name__)
            elif not value.strip():
                return "%s.%s must not be empty" % (action, arg)
        extra = set(step) - set(spec) - {"action"}
        if extra:
            return "%s has args it should not: %s" % (action, sorted(extra))
        if action == "scroll" and step["direction"] not in SCROLL_DIRECTIONS:
            return "bad scroll direction: %r" % (step["direction"],)
    return None
