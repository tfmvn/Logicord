def execute(context):
    member = context.data.get("member")
    # TODO: Discord API integration — kick member from guild
    return {"execution": "done", "outputs": {"result": True}}
