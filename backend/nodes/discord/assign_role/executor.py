def execute(context):
    member = context.data.get("member")
    role = context.data.get("role")
    # TODO: Discord API integration — assign role to member
    return {"execution": "done", "outputs": {"result": True}}
