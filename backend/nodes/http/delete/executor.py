def execute(context):
    values = context.current_node["values"]
    url = values.get("url", "")
    headers = context.data.get("headers", {})
    # TODO: HTTP client integration — make DELETE request to url with headers
    return {"execution": "done", "outputs": {"result": None, "statusCode": 0}}
