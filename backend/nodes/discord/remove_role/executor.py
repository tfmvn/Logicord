def execute(context):
    member = context.data.get("member")
    role = context.data.get("role")
    # TODO: Discord API integration — remove role from member
    return {"execution": "done", "outputs": {"result": True}}
