NodeDefinition = {
    "id": "discord.action.send_message",  # The immutable system ID
    "version": 1,  # Day 1 necessity for future-proofing
    "kind": "action",  # "trigger", "action", "logic", "event", etc.
    "metadata": {
        "title": "Send Message",  # UI display name
        "category": "Messages",  # UI side menu grouping
        "icon": "fa-paper-plane",  # UI icon
        "color": "#3BA55C",  # UI header background color
    },
    "ports": {
        "inputs": [
            {
                "id": "exec_in",
                "label": "Run",
                "data_type": "execution",  # Tells the UI/Engine what wire can connect here
            },
            {
                "id": "target_channel",
                "label": "Channel",
                "data_type": "discord_channel",
            },
        ],
        "outputs": [{"id": "exec_out", "label": "Next", "data_type": "execution"}],
    },
    "properties": [
        {
            "id": "content",  # The key used to save the user's input
            "label": "Message Content",  # The text above the input box
            "ui_type": "textarea",  # Tells React to render a big text box (not a tiny input)
            "default_value": "",
            "required": True,
        }
    ],
}
