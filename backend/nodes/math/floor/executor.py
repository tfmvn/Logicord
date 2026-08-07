import math

def execute(context):
    value = context.data.get("value", 0)
    return {"execution": "done", "outputs": {"result": math.floor(value)}}
