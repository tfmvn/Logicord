def execute(context):
    a = bool(context.data.get("a", False))
    b = bool(context.data.get("b", False))
    return {"execution": "done", "outputs": {"result": a != b}}
