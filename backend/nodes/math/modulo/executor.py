def execute(context):
    a = context.data.get("a", 0)
    b = context.data.get("b", 1)
    return {"execution": "done", "outputs": {"result": a % b}}
