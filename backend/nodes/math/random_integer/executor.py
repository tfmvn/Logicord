import random

def execute(context):
    values = context.current_node["values"]
    min_val = values.get("min", 0)
    max_val = values.get("max", 100)
    return {"execution": "done", "outputs": {"result": random.randint(min_val, max_val)}}
