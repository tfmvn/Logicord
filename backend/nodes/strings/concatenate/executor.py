def execute(context):
    a = str(context.data.get("a", ""))
    b = str(context.data.get("b", ""))
    return {"execution": "done", "outputs": {"result": a + b}}
