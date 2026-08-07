def execute(context):
    lst = context.data.get("list", [])
    return {"execution": "done", "outputs": {"result": len(lst)}}
