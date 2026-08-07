def execute(context):
    lst = list(context.data.get("list", []))
    index = context.data.get("index", -1)
    item = lst.pop(index)
    return {"execution": "done", "outputs": {"item": item, "result": lst}}
