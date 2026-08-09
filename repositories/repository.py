from abc import ABC, abstractmethod
from typing import List, Optional


class Repository(ABC):
    @abstractmethod
    def get_all_tasks(self) -> List[dict]:
        raise NotImplementedError()

    @abstractmethod
    def get_task(self, task_id: int) -> Optional[dict]:
        raise NotImplementedError()

    @abstractmethod
    def create_task(self, title: str) -> dict:
        raise NotImplementedError()

    @abstractmethod
    def update_task(self, task_id: int, title: str, done: bool) -> dict:
        raise NotImplementedError()

    @abstractmethod
    def delete_task(self, task_id: int) -> bool:
        raise NotImplementedError()
