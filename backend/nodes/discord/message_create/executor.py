def execute(context):
    # TODO replace this with actual discord event data

    channel = None
    message = None
    author = "Test User"
    content = "ping"

    return {
        "execution": "on_message",
        "outputs": {
            "message": message,
            "author": author,
            "channel": channel,
            "content": content,
        },
    }
