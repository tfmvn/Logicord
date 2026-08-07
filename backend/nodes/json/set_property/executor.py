import copy


def execute(context):
    obj = copy.deepcopy(context.data.get("object", {}))
    path = context.current_node["values"].get("path", "")
    value = context.data.get("value", None)
    keys = [k for k in path.split(".") if k]
    if not keys:
        return {"execution": "done", "outputs": {"result": obj}}
    target = obj
    for key in keys[:-1]:
        if isinstance(target, dict):
            target = target.setdefault(key, {})
        elif isinstance(target, list):
            idx = int(key)
            if idx >= len(target):
                target.extend([None] * (idx - len(target) + 1))
            if target[idx] is None:
                target[idx] = {}
            target = target[idx]
    if isinstance(target, dict):
        target[keys[-1]] = value
    return {"execution": "done", "outputs": {"result": obj}}
