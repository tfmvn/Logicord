def execute(context):
    guild = context.data.get("guild")
    values = context.current_node["values"]
    name = values.get("name", "New Role")
    color = values.get("color", "#FFFFFF")
    # TODO: Discord API integration — create role in guild
    return {"execution": "done", "outputs": {"result": None}}
