def execute(context):
    values = context.current_node["values"]
    url = values.get("url", "")
    headers = context.data.get("headers", {})
    body = context.data.get("body", None)
    # TODO: HTTP client integration — make PATCH request to url with headers and body
    return {"execution": "done", "outputs": {"result": None, "statusCode": 0}}
