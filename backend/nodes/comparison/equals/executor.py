def execute(context):
    a = context.data.get("a")
    b = context.data.get("b")
    return {"execution": "done", "outputs": {"result": a == b}}
