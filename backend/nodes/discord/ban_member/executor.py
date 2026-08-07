def execute(context):
    member = context.data.get("member")
    # TODO: Discord API integration — ban member from guild
    return {"execution": "done", "outputs": {"result": True}}
