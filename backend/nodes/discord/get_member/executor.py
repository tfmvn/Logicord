def execute(context):
    guild = context.data.get("guild")
    values = context.current_node["values"]
    user_id = values.get("userId", "")
    # TODO: Discord API integration — fetch member by user ID
    return {"execution": "done", "outputs": {"result": None}}
