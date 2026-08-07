def execute(context):
    condition = context.data.get("condition")
    if condition:
        return {"execution": "true", "outputs": {}}
    return {"execution": "false", "outputs": {}}
