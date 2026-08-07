def execute(context):
    # TODO: Engine needs to support iterative execution (loop-back to this node).
    # Currently returns the first item with 'loop' execution.
    items = context.data.get("list", [])
    index = context.data.get("index", 0)
    if index < len(items):
        return {
            "execution": "loop",
            "outputs": {
                "item": items[index],
                "index": index,
            }
        }
    return {"execution": "completed", "outputs": {}}
