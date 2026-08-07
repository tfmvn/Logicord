def execute(context):
    a = context.data.get("a", False)
    b = context.data.get("b", False)
    return {"execution": "done", "outputs": {"result": bool(a and b)}}
