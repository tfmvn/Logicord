def execute(context):
    # TODO: Engine needs to support iterative execution (loop-back to this node).
    condition = context.data.get("condition")
    if condition:
        return {"execution": "loop", "outputs": {}}
    return {"execution": "completed", "outputs": {}}
