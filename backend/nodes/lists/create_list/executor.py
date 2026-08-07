def execute(context):
    values = context.current_node["values"]
    items = values.get("items", [])
    return {"execution": "done", "outputs": {"result": list(items)}}
