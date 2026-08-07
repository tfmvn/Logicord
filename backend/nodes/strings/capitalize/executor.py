def execute(context):
    value = str(context.data.get("value", ""))
    return {"execution": "done", "outputs": {"result": value.capitalize()}}
