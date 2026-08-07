def execute(context):
    value = str(context.data.get("value", ""))
    prefix = str(context.data.get("prefix", ""))
    return {"execution": "done", "outputs": {"result": value.startswith(prefix)}}
