def execute(context):
    message = context.data.get("message")
    content = context.data.get("content", "")
    # TODO: Discord API integration — edit message content
    return {"execution": "done", "outputs": {"result": message}}
