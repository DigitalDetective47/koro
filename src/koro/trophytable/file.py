from abc import ABC, abstractmethod
from collections.abc import Mapping, Sequence
from typing import TYPE_CHECKING, Any, Final

from .. import StageID
from . import TrophyRow, TrophyTable

if TYPE_CHECKING:
    from _typeshed import StrOrBytesPath
else:
    StrOrBytesPath = Any


__all__: Final[Sequence[str]] = ("FileTrophyTable",)


class FileTrophyTable(TrophyTable, ABC):
    __match_args__ = ("path",)
    __slots__ = ("_path",)

    _path: StrOrBytesPath

    def __init__(self, path: StrOrBytesPath, /) -> None:
        self._path = path

    @staticmethod
    @abstractmethod
    def deserialize(data: bytes, /) -> Mapping[StageID, TrophyRow]:
        pass

    def __eq__(self, other: object, /) -> bool:
        return (
            self.path == other.path
            if isinstance(other, FileTrophyTable)
            and (isinstance(other, type(self)) or isinstance(self, type(other)))
            else NotImplemented
        )

    def __hash__(self) -> int:
        return hash(self.path)

    def load(self) -> Mapping[StageID, TrophyRow]:
        with open(self.path, "rb") as f:
            return self.deserialize(f.read())

    @property
    def path(self) -> StrOrBytesPath:
        return self._path

    def __repr__(self) -> str:
        return f"{type(self).__name__}({self.path!r})"

    def save(self, data: Mapping[StageID, TrophyRow], /) -> None:
        with open(self.path, "wb") as f:
            f.write(self.serialize(data))

    @staticmethod
    @abstractmethod
    def serialize(trophies: Mapping[StageID, TrophyRow], /) -> bytes:
        pass
