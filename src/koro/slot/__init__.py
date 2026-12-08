from abc import ABC, abstractmethod
from collections.abc import Sequence
from typing import Final

from ..stage import Stage

__all__: Final[Sequence[str]] = ("Slot",)


class Slot(ABC):
    __slots__ = ()

    def __bool__(self) -> bool:
        """Return whether this slot is filled."""
        return self.load() is not None

    @abstractmethod
    def load(self) -> Stage | None:
        pass

    @abstractmethod
    def save(self, data: Stage | None, /) -> None:
        pass
