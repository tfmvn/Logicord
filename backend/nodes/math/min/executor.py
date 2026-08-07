def execute(context):
    a = context.data.get("a", 0)
    b = context.data.get("b", 0)
    return {"execution": "done", "outputs": {"result": min(a, b)}}
