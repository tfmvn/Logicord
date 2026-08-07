def execute(context):
    lst = list(context.data.get("list", []))
    lst.reverse()
    return {"execution": "done", "outputs": {"result": lst}}
