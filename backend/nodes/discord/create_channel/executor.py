def execute(context):
    guild = context.data.get("guild")
    values = context.current_node["values"]
    name = values.get("name", "new-channel")
    channel_type = values.get("channelType", "text")
    # TODO: Discord API integration — create channel in guild
    return {"execution": "done", "outputs": {"result": None}}
