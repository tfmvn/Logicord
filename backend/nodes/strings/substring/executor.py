def execute(context):
    value = str(context.data.get("value", ""))
    values = context.current_node["values"]
    start = values.get("start", 0)
    end = values.get("end", len(value))
    return {"execution": "done", "outputs": {"result": value[start:end]}}
