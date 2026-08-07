def execute(context):
    value = str(context.data.get("value", ""))
    values = context.current_node["values"]
    find = values.get("find", "")
    replacement = values.get("replacement", "")
    return {"execution": "done", "outputs": {"result": value.replace(find, replacement)}}
