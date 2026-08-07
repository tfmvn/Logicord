def execute(context):
    value = str(context.data.get("value", ""))
    values = context.current_node["values"]
    separator = values.get("separator", ",")
    return {"execution": "done", "outputs": {"result": value.split(separator)}}
