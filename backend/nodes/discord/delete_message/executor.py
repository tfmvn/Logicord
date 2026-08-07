def execute(context):
    message = context.data.get("message")
    # TODO: Discord API integration — delete message
    return {"execution": "done", "outputs": {"result": True}}
