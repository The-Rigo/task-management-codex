from app.core.errors import Problem
from app.services.task_ports import TaskPort


class Tasks:
    def __init__(self, repo: TaskPort, owner):
        self.repo, self.owner = repo, owner

    def require(self, item):
        if not item:
            raise Problem(404, "TASK_NOT_FOUND", "Tarea no encontrada")
        return item

    def add(self, fields):
        return self.repo.add(self.owner, fields)

    def get(self, id):
        return self.require(self.repo.get(self.owner, id))

    def page(self, filters):
        return self.repo.page(self.owner, **filters)

    def update(self, id, changes):
        return self.require(self.repo.update(self.owner, id, changes))

    def remove(self, id):
        self.require(self.repo.remove(self.owner, id))
