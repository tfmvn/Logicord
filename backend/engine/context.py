class Context:
    def __init__(self, project):
        self.project = project
        self.data = {}
        self.variables = {variable["name"]: variable["value"] for variable in project["variables"]}
        self.current_node = None
