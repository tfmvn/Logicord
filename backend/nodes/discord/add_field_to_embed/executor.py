def execute(context):
    embed = dict(context.data.get("embed", {}))
    values = context.current_node["values"]
    field_name = values.get("fieldName", "")
    field_value = values.get("fieldValue", "")
    if "fields" not in embed:
        embed["fields"] = []
    embed["fields"].append({"name": field_name, "value": field_value})
    return {"execution": "done", "outputs": {"result": embed}}
