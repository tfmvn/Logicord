def execute(context):
    value = context.data.get("value", 0)
    min_val = context.data.get("min", value)
    max_val = context.data.get("max", value)
    result = max(min_val, min(value, max_val))
    return {"execution": "done", "outputs": {"result": result}}
