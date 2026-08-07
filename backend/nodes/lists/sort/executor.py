def execute(context):
    lst = list(context.data.get("list", []))
    values = context.current_node["values"]
    reverse = values.get("reverse", False)
    return {"execution": "done", "outputs": {"result": sorted(lst, reverse=reverse)}}
