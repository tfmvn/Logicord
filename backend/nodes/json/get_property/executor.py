def execute(context):
    obj = context.data.get("object", {})
    path = context.current_node["values"].get("path", "")
    result = obj
    for key in path.split("."):
        if not key:
            continue
        if isinstance(result, dict):
            result = result.get(key)
        elif isinstance(result, list):
            result = result[int(key)]
        else:
            return {"execution": "done", "outputs": {"result": None}}
    return {"execution": "done", "outputs": {"result": result}}
