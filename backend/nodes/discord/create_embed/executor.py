def execute(context):
    values = context.current_node["values"]
    embed = {
        "title": values.get("title", ""),
        "description": values.get("description", ""),
        "color": values.get("color", "#0099ff"),
    }
    return {"execution": "done", "outputs": {"result": embed}}
