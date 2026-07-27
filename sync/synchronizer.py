"""sync/synchronizer.py"""
from sync.differ import Differ

class Synchronizer:

    def __init__(self, repository):

        self.repository = repository

    def synchronize(self, tasks):

        previous = self.repository.load_all()

        diff = Differ.compare(
            previous,
            tasks,
        )

        for task in diff.added:
            self.repository.save(task)

        for change in diff.modified:
            self.repository.save(change.new)

        for task in diff.removed:
            self.repository.delete(task.id)

        return diff