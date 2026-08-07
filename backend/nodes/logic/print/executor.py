def execute(context):
    # TODO: Use the engine's native input-port system when it is available.
    # Currently the runtime populates context.data with values keyed by port ID.
    value = context.data.get("value")
    print(value)
    return {"execution": "done", "outputs": {}}
