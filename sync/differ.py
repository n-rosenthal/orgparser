"""sync/differ.py

Determina as diferenças entre tarefas extraídas do documento Org e
tarefas persistidas no banco de dados.
"""

from __future__ import annotations

from dataclasses import dataclass, field

from model.task import Task


@dataclass(slots=True)
class ModifiedTask:
    """Representa uma alteração em uma tarefa."""

    old: Task
    new: Task


@dataclass(slots=True)
class Diff:
    """Resultado da comparação entre dois conjuntos de tarefas."""

    added: list[Task] = field(default_factory=list)

    removed: list[Task] = field(default_factory=list)

    modified: list[ModifiedTask] = field(default_factory=list)

    unchanged: list[Task] = field(default_factory=list)

    @property
    def is_empty(self) -> bool:
        return (
            not self.added
            and not self.removed
            and not self.modified
        )

    def summary(self) -> str:

        return (
            f"+{len(self.added)} "
            f"~{len(self.modified)} "
            f"-{len(self.removed)} "
            f"={len(self.unchanged)}"
        )
        
class Differ:
    """Compara duas coleções de Task."""

    @staticmethod
    def compare(
        old_tasks: list[Task],
        new_tasks: list[Task],
    ) -> Diff:

        diff = Diff()

        old = {
            task.id: task
            for task in old_tasks
        }

        new = {
            task.id: task
            for task in new_tasks
        }

        #
        # Inserções e modificações
        #
        for task_id, new_task in new.items():

            old_task = old.get(task_id)

            if old_task is None:

                diff.added.append(new_task)

                continue

            if old_task == new_task:

                diff.unchanged.append(new_task)

            else:

                diff.modified.append(
                    ModifiedTask(
                        old=old_task,
                        new=new_task,
                    )
                )

        #
        # Remoções
        #
        for task_id, old_task in old.items():

            if task_id not in new:

                diff.removed.append(old_task)

        return diff        