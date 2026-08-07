import json


def execute(context):
    value = context.data.get("value", "")
    return {"execution": "done", "outputs": {"result": json.loads(value)}}
