def execute(context):
    lst = list(context.data.get("list", []))
    item = context.data.get("item", None)
    if item in lst:
        lst.remove(item)
    return {"execution": "done", "outputs": {"result": lst}}
