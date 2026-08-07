def execute(context):
    base = context.data.get("base", 0)
    exponent = context.data.get("exponent", 0)
    return {"execution": "done", "outputs": {"result": base ** exponent}}
