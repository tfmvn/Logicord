def execute(context):
    value = context.data.get("value", False)
    return {"execution": "done", "outputs": {"result": not bool(value)}}
