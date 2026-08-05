template = {
    "metadata": {
        "name": "",
        "version": "",
        "description": "",
        "author": {"name": ""},
    },
    "variables": [],
    "settings": {
        "autosave": True,
        "grid": {"enabled": True, "snap": True},
        "theme": "",
    },
    "graph": {
        "nodes": [],
        "connections": [],
        "viewport": {"x": 0, "y": 0, "zoom": 1},
        "metadata": {"entryPoints": []},
        "comments": [],
        "groups": [],
    },
}


project = {"metadata": {"name": "Welcome Bot", "author": {}}}


for i, key in enumerate(template):
    print(i, key)
