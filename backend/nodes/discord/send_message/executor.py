def execute(context):
    values = context.current_node["values"]

    channel = context.data.get("channel")
    content = values["content"]

    if channel is None:
        print(content)  # temporary fallback
    else:
        # later:
        # await channel.send(content)
        pass

    return {"execution" : "done", "outputs" : {}}
