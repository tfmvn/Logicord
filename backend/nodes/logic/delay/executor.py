import time


def execute(context):
    values = context.current_node["values"]
    duration = values.get("duration", 1)
    unit = values.get("unit", "seconds")
    seconds = {
        "milliseconds": duration / 1000,
        "seconds": duration,
        "minutes": duration * 60,
        "hours": duration * 3600,
    }.get(unit, duration)
    time.sleep(seconds)
    return {"execution": "done", "outputs": {}}
