def execute(context):
    values = context.current_node["values"]
    path = values.get("path", "")
    # TODO: File I/O integration — add security validation for file paths
    with open(path, "r") as f:
        content = f.read()
    return {"execution": "done", "outputs": {"result": content}}
