def execute(context):
    value = str(context.data.get("value", ""))
    substring = str(context.data.get("substring", ""))
    return {"execution": "done", "outputs": {"result": substring in value}}
