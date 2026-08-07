def execute(context):
    guild = context.data.get("guild")
    values = context.current_node["values"]
    name = values.get("name")
    # TODO: Discord API integration — edit guild properties
    return {"execution": "done", "outputs": {"result": guild}}
