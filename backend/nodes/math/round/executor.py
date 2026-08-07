def execute(context):
    value = context.data.get("value", 0)
    return {"execution": "done", "outputs": {"result": round(value)}}
