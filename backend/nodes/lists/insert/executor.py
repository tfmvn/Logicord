def execute(context):
    lst = list(context.data.get("list", []))
    item = context.data.get("item", None)
    index = context.data.get("index", 0)
    lst.insert(index, item)
    return {"execution": "done", "outputs": {"result": lst}}
