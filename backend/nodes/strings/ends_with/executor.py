def execute(context):
    value = str(context.data.get("value", ""))
    suffix = str(context.data.get("suffix", ""))
    return {"execution": "done", "outputs": {"result": value.endswith(suffix)}}
