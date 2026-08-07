def execute(context):
    lst = context.data.get("list", [])
    item = context.data.get("item", None)
    return {"execution": "done", "outputs": {"result": item in lst}}
