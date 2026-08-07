def execute(context):
    lst = list(context.data.get("list", []))
    item = context.data.get("item", None)
    lst.append(item)
    return {"execution": "done", "outputs": {"result": lst}}
