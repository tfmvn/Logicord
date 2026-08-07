from backend.registry.registry import Registry
from backend.graph.loader import GraphLoader
from backend.graph.validator import GraphValidator


class Serializer:
    def __init__(self):
        self.registry = Registry()
        self.registry.load()
        self.loader = GraphLoader()
        self.validator = GraphValidator(self.registry)

    def load(self, path):
        project = self.loader.load(path)
        return self.validator.validate(project)

    def save(self, path, project):
        result = self.validator.validate(project)
        if self.validator.errors:
            return result

        self.loader.save(path, project)
        return True
