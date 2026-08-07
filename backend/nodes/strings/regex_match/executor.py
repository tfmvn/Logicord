import re

def execute(context):
    value = str(context.data.get("value", ""))
    values = context.current_node["values"]
    pattern = values.get("pattern", "")
    return {"execution": "done", "outputs": {"result": bool(re.search(pattern, value))}}
