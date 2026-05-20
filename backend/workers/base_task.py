from __future__ import annotations

from celery import Task


class BaseTask(Task):
    abstract = True

    def __call__(self, *args: object, **kwargs: object) -> object:
        self.log.info(
            "Starting task %s with args=%s kwargs=%s",
            self.name,
            args,
            kwargs,
        )
        return super().__call__(*args, **kwargs)

    def on_failure(self, exc: BaseException, task_id: str, args: tuple, kwargs: dict, einfo: object) -> None:
        self.log.error(
            "Task failure %s id=%s args=%s kwargs=%s error=%s",
            self.name,
            task_id,
            args,
            kwargs,
            exc,
            exc_info=exc,
        )
        if hasattr(einfo, "traceback"):
            self.log.error("Traceback for task %s: %s", self.name, einfo.traceback)
        super().on_failure(exc, task_id, args, kwargs, einfo)

    def after_return(self, status: str, retval: object, task_id: str, args: tuple, kwargs: dict, einfo: object) -> None:
        self.log.info(
            "Task %s completed with status=%s task_id=%s",
            self.name,
            status,
            task_id,
        )
        super().after_return(status, retval, task_id, args, kwargs, einfo)
