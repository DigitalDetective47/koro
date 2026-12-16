from __future__ import annotations

from abc import ABC, abstractmethod
from collections.abc import Iterable, Mapping, Sequence
from enum import Enum, Flag, unique
from io import StringIO
from operator import index
from sys import maxsize
from typing import Any, Final, Iterator, Literal, SupportsIndex, overload

from .model import DecorationModel, DeviceModel, PartModel

__all__: Final[Sequence[str]] = (
    "Ant",
    "BasePart",
    "BlinkingTile",
    "Bumper",
    "Cannon",
    "ConveyorBelt",
    "DashTunnel",
    "Drawbridge",
    "Fan",
    "FixedSpeedDevice",
    "Gear",
    "Goal",
    "GreenCrystal",
    "KororinCapsule",
    "Magnet",
    "MagnetSegment",
    "MagnifyingGlass",
    "MelodyTile",
    "MovingCurve",
    "MovingTile",
    "Part",
    "Press",
    "ProgressMarker",
    "Punch",
    "Scissors",
    "SeesawBlock",
    "SizeTunnel",
    "SlidingTile",
    "Spring",
    "Start",
    "Thorn",
    "TimedDevice",
    "ToyTrain",
    "TrainTrack",
    "Turntable",
    "UpsideDownBall",
    "UpsideDownStageDevice",
    "Warp",
)

_DASH_TUNNEL_COSTS: Final[
    Mapping[Literal[DeviceModel.DashTunnelA, DeviceModel.DashTunnelB], Literal[35, 100]]
] = frozendict({DeviceModel.DashTunnelA: 35, DeviceModel.DashTunnelB: 100})
_MOVING_TILE_COSTS: Final[
    Mapping[
        Literal[
            PartModel.Tile10x10,
            PartModel.Tile20x20,
            PartModel.TileA30x30,
            PartModel.TileA30x90,
            PartModel.Tile90x90,
            PartModel.HoleB90x90,
            PartModel.FunnelPipe,
            PartModel.StraightPipe,
        ],
        Literal[20, 35, 40, 50, 65, 70],
    ]
] = frozendict(
    {
        PartModel.Tile10x10: 20,
        PartModel.Tile20x20: 70,
        PartModel.TileA30x30: 70,
        PartModel.TileA30x90: 35,
        PartModel.Tile90x90: 40,
        PartModel.HoleB90x90: 40,
        PartModel.FunnelPipe: 50,
        PartModel.StraightPipe: 65,
    }
)


class BasePart(ABC):
    """Base class for all stage elements"""

    __match_args__ = ("x_pos", "y_pos", "z_pos", "x_rot", "y_rot", "z_rot")
    __slots__ = ("_x_pos", "_x_rot", "_y_pos", "_y_rot", "_z_pos", "_z_rot")

    _x_pos: float
    _x_rot: float
    _y_pos: float
    _y_rot: float
    _z_pos: float
    _z_rot: float

    def __init__(
        self,
        x_pos: float,
        y_pos: float,
        z_pos: float,
        x_rot: float,
        y_rot: float,
        z_rot: float,
    ) -> None:
        self._x_pos = x_pos
        self._x_rot = x_rot
        self._y_pos = y_pos
        self._y_rot = y_rot
        self._z_pos = z_pos
        self._z_rot = z_rot

    @property
    @abstractmethod
    def cost(self) -> int:
        """The number of kororin points that this part costs to place."""

    def __hash__(self) -> int:
        return hash(
            (
                type(self),
                self.x_pos,
                self.y_pos,
                self.z_pos,
                self.x_rot,
                self.y_rot,
                self.z_rot,
            )
        )

    def __repr__(self) -> str:
        return f"{type(self).__name__}({self.x_pos!r}, {self.y_pos!r}, {self.z_pos!r}, {self.x_rot!r}, {self.y_rot!r}, {self.z_rot!r})"

    @property
    def x_pos(self) -> float:
        """Positive is right, negative is left"""
        return self._x_pos

    @property
    def x_rot(self) -> float:
        """Represented in degrees from 0 to 360
        Positive turns top face front, negative turns top face back
        """
        return self._x_rot

    @property
    def y_pos(self) -> float:
        """Positive is up, negative is down"""
        return self._y_pos

    @property
    def y_rot(self) -> float:
        """Represented in degrees from 0 to 360
        Positive turns front face right, negative turns front face left
        """
        return self._y_rot

    @property
    def z_pos(self) -> float:
        """Positive is front, negative is back"""
        return self._z_pos

    @property
    def z_rot(self) -> float:
        """Represented in degrees from 0 to 360
        Positive turns top face left, negative turns top face right
        """
        return self._z_rot


class Part(BasePart):
    """(Usually) static model that has no behavior other than being solid."""

    __slots__ = ("_shape",)

    _shape: PartModel | DecorationModel

    def __init__(
        self,
        x_pos: float,
        y_pos: float,
        z_pos: float,
        x_rot: float,
        y_rot: float,
        z_rot: float,
        *,
        shape: PartModel | DecorationModel,
    ) -> None:
        super().__init__(x_pos, y_pos, z_pos, x_rot, y_rot, z_rot)
        self._shape = shape

    @property
    def cost(self) -> Literal[10, 15, 20]:
        if isinstance(self.shape, DecorationModel):
            return 20
        elif self.shape in frozenset(
            {
                PartModel.MagmaTile,
                PartModel.SlipperyTile,
                PartModel.StickyTile,
                PartModel.InvisibleTile,
            }
        ):
            return 15
        else:
            return 10

    def __eq__(self, other: Any, /) -> bool:
        return (
            (
                self.x_pos == other.x_pos
                and self.y_pos == other.y_pos
                and self.z_pos == other.z_pos
                and self.x_rot == other.x_rot
                and self.y_rot == other.y_rot
                and self.z_rot == other.z_rot
                and self.shape is other.shape
            )
            if isinstance(other, Part)
            else NotImplemented
        )

    def __hash__(self) -> int:
        return hash(
            (
                type(self),
                self.x_pos,
                self.y_pos,
                self.z_pos,
                self.x_rot,
                self.y_rot,
                self.z_rot,
                self.shape,
            )
        )

    @property
    def shape(self) -> PartModel | DecorationModel:
        return self._shape

    def __repr__(self) -> str:
        return f"{type(self).__name__}({self.x_pos!r}, {self.y_pos!r}, {self.z_pos!r}, {self.x_rot!r}, {self.y_rot!r}, {self.z_rot!r}, shape={self.shape!r})"


class Start(BasePart):
    __slots__ = ()

    @property
    def cost(self) -> Literal[0]:
        return 0

    def __eq__(self, other: Any, /) -> bool:
        return (
            (
                self.x_pos == other.x_pos
                and self.y_pos == other.y_pos
                and self.z_pos == other.z_pos
                and self.x_rot == other.x_rot
                and self.y_rot == other.y_rot
                and self.z_rot == other.z_rot
            )
            if isinstance(other, Start)
            else NotImplemented
        )


class Goal(BasePart):
    __slots__ = ()

    @property
    def cost(self) -> Literal[0]:
        return 0

    def __eq__(self, other: Any, /) -> bool:
        return (
            (
                self.x_pos == other.x_pos
                and self.y_pos == other.y_pos
                and self.z_pos == other.z_pos
                and self.x_rot == other.x_rot
                and self.y_rot == other.y_rot
                and self.z_rot == other.z_rot
            )
            if isinstance(other, Goal)
            else NotImplemented
        )


class ProgressMarker(BasePart):
    """Either a crystal (when progress is odd) or a respawn (when progress is even)"""

    __slots__ = ("_progress",)

    _progress: Literal[1, 2, 3, 4, 5, 6, 7, 8, 9, 10]

    def __init__(
        self,
        x_pos: float,
        y_pos: float,
        z_pos: float,
        x_rot: float,
        y_rot: float,
        z_rot: float,
        *,
        progress: Literal[1, 2, 3, 4, 5, 6, 7, 8, 9, 10],
    ) -> None:
        super().__init__(x_pos, y_pos, z_pos, x_rot, y_rot, z_rot)
        self._progress = progress

    @property
    def cost(self) -> Literal[15, 0]:
        return 15 if self.progress & 1 else 0

    def __eq__(self, other: Any, /) -> bool:
        return (
            (
                self.x_pos == other.x_pos
                and self.y_pos == other.y_pos
                and self.z_pos == other.z_pos
                and self.x_rot == other.x_rot
                and self.y_rot == other.y_rot
                and self.z_rot == other.z_rot
                and self.progress == other.progress
            )
            if isinstance(other, ProgressMarker)
            else NotImplemented
        )

    def __hash__(self) -> int:
        return hash(
            (
                type(self),
                self.x_pos,
                self.y_pos,
                self.z_pos,
                self.x_rot,
                self.y_rot,
                self.z_rot,
                self.progress & 1,
            )
        )

    @property
    def progress(self) -> Literal[1, 2, 3, 4, 5, 6, 7, 8, 9, 10]:
        """The number displayed above the object. Controls which crystals are required to enable a respawn."""
        return self._progress

    def __repr__(self) -> str:
        return f"{type(self).__name__}({self.x_pos!r}, {self.y_pos!r}, {self.z_pos!r}, {self.x_rot!r}, {self.y_rot!r}, {self.z_rot!r}, progress={self.progress!r})"


@unique
class Speed(Enum):
    SLOW = 55
    NORMAL = 39
    FAST = 23


class FixedSpeedDevice(BasePart, ABC):
    """Device template for devices with speeds that can be set to Slow, Normal, or Fast"""

    __slots__ = ("_speed",)

    _speed: Speed

    def __init__(
        self,
        x_pos: float,
        y_pos: float,
        z_pos: float,
        x_rot: float,
        y_rot: float,
        z_rot: float,
        *,
        speed: Speed = Speed.NORMAL,
    ) -> None:
        super().__init__(x_pos, y_pos, z_pos, x_rot, y_rot, z_rot)
        self._speed = speed

    def __hash__(self) -> int:
        return hash(
            (
                type(self),
                self.x_pos,
                self.y_pos,
                self.z_pos,
                self.x_rot,
                self.y_rot,
                self.z_rot,
                self.speed,
            )
        )

    def __repr__(self) -> str:
        return (
            f"{type(self).__name__}({self.x_pos!r}, {self.y_pos!r}, {self.z_pos!r}, {self.x_rot!r}, {self.y_rot!r}, {self.z_rot!r}, speed={self.speed!r})"
            if self.speed is not Speed.NORMAL
            else f"{type(self).__name__}({self.x_pos!r}, {self.y_pos!r}, {self.z_pos!r}, {self.x_rot!r}, {self.y_rot!r}, {self.z_rot!r})"
        )

    @property
    def speed(self) -> Speed:
        return self._speed


class MovingTile(FixedSpeedDevice):
    """A part that moves in a straight line."""

    @unique
    class Walls(Flag):
        BACK = 8
        FRONT = 2
        LEFT = 4
        RIGHT = 1

    __slots__ = (
        "_dest_x",
        "_dest_y",
        "_dest_z",
        "_shape",
        "_switch",
        "_walls",
    )

    _dest_x: float
    _dest_y: float
    _dest_z: float
    _shape: Literal[
        PartModel.Tile10x10,
        PartModel.Tile20x20,
        PartModel.TileA30x30,
        PartModel.TileA30x90,
        PartModel.Tile90x90,
        PartModel.HoleB90x90,
        PartModel.FunnelPipe,
        PartModel.StraightPipe,
    ]
    _switch: bool
    _walls: Walls

    def __init__(
        self,
        x_pos: float,
        y_pos: float,
        z_pos: float,
        x_rot: float,
        y_rot: float,
        z_rot: float,
        *,
        dest_x: float,
        dest_y: float,
        dest_z: float,
        shape: Literal[
            PartModel.Tile10x10,
            PartModel.Tile20x20,
            PartModel.TileA30x30,
            PartModel.TileA30x90,
            PartModel.Tile90x90,
            PartModel.HoleB90x90,
            PartModel.FunnelPipe,
            PartModel.StraightPipe,
        ],
        speed: Speed = Speed.NORMAL,
        switch: bool = False,
        walls: Walls = Walls(0),
    ) -> None:
        match shape:
            case PartModel.Tile20x20 | PartModel.TileA30x30:
                pass
            case PartModel.FunnelPipe | PartModel.StraightPipe:
                if switch:
                    raise ValueError("Moving pipes cannot be switches")
            case _:
                if walls:
                    raise ValueError("Invalid shape for wall attachment")
        super().__init__(x_pos, y_pos, z_pos, x_rot, y_rot, z_rot, speed=speed)
        self._dest_x = dest_x
        self._dest_y = dest_y
        self._dest_z = dest_z
        self._shape = shape
        self._switch = switch
        self._walls = walls

    @property
    def cost(self) -> Literal[20, 35, 40, 50, 65, 70]:
        return _MOVING_TILE_COSTS[self.shape]

    @property
    def dest_x(self) -> float:
        """Positive is right, negative is left"""
        return self._dest_x

    @property
    def dest_y(self) -> float:
        return self._dest_y

    @property
    def dest_z(self) -> float:
        """Positive is front, negative is back"""
        return self._dest_z

    def __eq__(self, other: Any, /) -> bool:
        return (
            (
                self.x_pos == other.x_pos
                and self.y_pos == other.y_pos
                and self.z_pos == other.z_pos
                and self.x_rot == other.x_rot
                and self.y_rot == other.y_rot
                and self.z_rot == other.z_rot
                and self.shape is other.shape
                and self.speed is other.speed
                and self.walls is other.walls
                and self.dest_x == other.dest_x
                and self.dest_y == other.dest_y
                and self.dest_z == other.dest_z
            )
            if isinstance(other, MovingTile)
            else NotImplemented
        )

    def __hash__(self) -> int:
        return hash(
            (
                type(self),
                self.x_pos,
                self.y_pos,
                self.z_pos,
                self.x_rot,
                self.y_rot,
                self.z_rot,
                self.shape,
                self.speed,
                self.walls,
                self.dest_x,
                self.dest_y,
                self.dest_z,
            )
        )

    def __repr__(self) -> str:
        with StringIO(
            f"{type(self).__name__}({self.x_pos!r}, {self.y_pos!r}, {self.z_pos!r}, {self.x_rot!r}, {self.y_rot!r}, {self.z_rot!r}, dest_x={self.dest_x!r}, dest_y={self.dest_y!r}, dest_z={self.dest_z!r}, shape={self.shape!r}"
        ) as ret:
            if self.speed is not Speed.NORMAL:
                ret.write(f", speed={self.speed!r}")
            if self.switch:
                ret.write(f", switch={self.switch!r}")
            if self.walls:
                ret.write(f", walls={self.walls!r}")
            ret.write(")")
            return ret.getvalue()

    @property
    def shape(
        self,
    ) -> Literal[
        PartModel.Tile10x10,
        PartModel.Tile20x20,
        PartModel.TileA30x30,
        PartModel.TileA30x90,
        PartModel.Tile90x90,
        PartModel.HoleB90x90,
        PartModel.FunnelPipe,
        PartModel.StraightPipe,
    ]:
        """The appearance of this moving tile."""
        return self._shape

    @property
    def switch(self) -> bool:
        """Whether this moving tile must be touched in order to move."""
        return self._switch

    @property
    def walls(self) -> Walls:
        return self._walls


class MovingCurve(FixedSpeedDevice):
    __slots__ = ("_shape",)

    _shape: Literal[PartModel.CurveS, PartModel.CurveM, PartModel.CurveL]

    def __init__(
        self,
        x_pos: float,
        y_pos: float,
        z_pos: float,
        x_rot: float,
        y_rot: float,
        z_rot: float,
        *,
        shape: Literal[PartModel.CurveS, PartModel.CurveM, PartModel.CurveL],
        speed: Speed = Speed.NORMAL,
    ) -> None:
        super().__init__(x_pos, y_pos, z_pos, x_rot, y_rot, z_rot, speed=speed)
        self._shape = shape

    @property
    def cost(self) -> Literal[25]:
        return 25

    def __eq__(self, other: Any, /) -> bool:
        return (
            (
                self.x_pos == other.x_pos
                and self.y_pos == other.y_pos
                and self.z_pos == other.z_pos
                and self.x_rot == other.x_rot
                and self.y_rot == other.y_rot
                and self.z_rot == other.z_rot
                and self.shape is other.shape
                and self.speed is other.speed
            )
            if isinstance(other, MovingCurve)
            else NotImplemented
        )

    def __hash__(self) -> int:
        return hash(
            (
                type(self),
                self.x_pos,
                self.y_pos,
                self.z_pos,
                self.x_rot,
                self.y_rot,
                self.z_rot,
                self.shape,
                self.speed,
            )
        )

    def __repr__(self) -> str:
        return (
            f"{type(self).__name__}({self.x_pos!r}, {self.y_pos!r}, {self.z_pos!r}, {self.x_rot!r}, {self.y_rot!r}, {self.z_rot!r}, shape={self.shape!r}, speed={self.speed!r})"
            if self.speed is not Speed.NORMAL
            else f"{type(self).__name__}({self.x_pos!r}, {self.y_pos!r}, {self.z_pos!r}, {self.x_rot!r}, {self.y_rot!r}, {self.z_rot!r}, shape={self.shape!r})"
        )

    @property
    def shape(self) -> Literal[PartModel.CurveS, PartModel.CurveM, PartModel.CurveL]:
        return self._shape


class SlidingTile(BasePart):
    __slots__ = ()

    @property
    def cost(self) -> Literal[100]:
        return 100

    def __eq__(self, other: Any, /) -> bool:
        return (
            (
                self.x_pos == other.x_pos
                and self.y_pos == other.y_pos
                and self.z_pos == other.z_pos
                and self.x_rot == other.x_rot
                and self.y_rot == other.y_rot
                and self.z_rot == other.z_rot
            )
            if isinstance(other, SlidingTile)
            else NotImplemented
        )


class ConveyorBelt(BasePart):
    __slots__ = ("_reversing",)

    _reversing: bool

    def __init__(
        self,
        x_pos: float,
        y_pos: float,
        z_pos: float,
        x_rot: float,
        y_rot: float,
        z_rot: float,
        *,
        reversing: bool = False,
    ) -> None:
        super().__init__(x_pos, y_pos, z_pos, x_rot, y_rot, z_rot)
        self._reversing = reversing

    @property
    def cost(self) -> Literal[60]:
        return 60

    def __eq__(self, other: Any, /) -> bool:
        return (
            (
                self.x_pos == other.x_pos
                and self.y_pos == other.y_pos
                and self.z_pos == other.z_pos
                and self.x_rot == other.x_rot
                and self.y_rot == other.y_rot
                and self.z_rot == other.z_rot
                and self.reversing is other.reversing
            )
            if isinstance(other, ConveyorBelt)
            else NotImplemented
        )

    def __hash__(self) -> int:
        return hash(
            (
                type(self),
                self.x_pos,
                self.y_pos,
                self.z_pos,
                self.x_rot,
                self.y_rot,
                self.z_rot,
                self.reversing,
            )
        )

    def __repr__(self) -> str:
        return (
            f"{type(self).__name__}({self.x_pos!r}, {self.y_pos!r}, {self.z_pos!r}, {self.x_rot!r}, {self.y_rot!r}, {self.z_rot!r}, reversing={self.reversing!r})"
            if self.reversing
            else super().__repr__()
        )

    @property
    def reversing(self) -> bool:
        return self._reversing


class MagnetSegment(BasePart):
    __slots__ = ("_shape",)

    _shape: Literal[
        DeviceModel.EndMagnet,
        DeviceModel.StraightMagnet,
        DeviceModel.CurveMagnetL,
        DeviceModel.CurveMagnetS,
    ]

    def __init__(
        self,
        x_pos: float,
        y_pos: float,
        z_pos: float,
        x_rot: float,
        y_rot: float,
        z_rot: float,
        *,
        shape: Literal[
            DeviceModel.EndMagnet,
            DeviceModel.StraightMagnet,
            DeviceModel.CurveMagnetL,
            DeviceModel.CurveMagnetS,
        ],
    ) -> None:
        super().__init__(x_pos, y_pos, z_pos, x_rot, y_rot, z_rot)
        self._shape = shape

    @property
    def cost(self) -> Literal[15]:
        return 15

    def __eq__(self, other: Any, /) -> bool:
        return (
            (
                self.x_pos == other.x_pos
                and self.y_pos == other.y_pos
                and self.z_pos == other.z_pos
                and self.x_rot == other.x_rot
                and self.y_rot == other.y_rot
                and self.z_rot == other.z_rot
                and self.shape is other.shape
            )
            if isinstance(other, MagnetSegment)
            else NotImplemented
        )

    def __hash__(self) -> int:
        return hash(
            (
                type(self),
                self.x_pos,
                self.y_pos,
                self.z_pos,
                self.x_rot,
                self.y_rot,
                self.z_rot,
                self.shape,
            )
        )

    def __repr__(self) -> str:
        return f"{type(self).__name__}({self.x_pos!r}, {self.y_pos!r}, {self.z_pos!r}, {self.x_rot!r}, {self.y_rot!r}, {self.z_rot!r}, shape={self.shape!r})"

    @property
    def shape(self) -> Literal[
        DeviceModel.EndMagnet,
        DeviceModel.StraightMagnet,
        DeviceModel.CurveMagnetL,
        DeviceModel.CurveMagnetS,
    ]:
        return self._shape


class Magnet(BasePart, Sequence[MagnetSegment]):
    __slots__ = ("_segments",)

    _segments: tuple[MagnetSegment, ...]

    def __init__(self, iterable: Iterable[MagnetSegment] = (), /) -> None:
        self._segments = tuple(iterable)
        if len(self) < 2:
            raise ValueError("Magnets must contain at least 2 elements")
        elif len(frozenset(self)) < len(self):
            raise ValueError("Magnets may not contain duplicate elements")
        elif (
            self[0].shape is not DeviceModel.EndMagnet
            or self[-1].shape is not DeviceModel.EndMagnet
        ):
            raise ValueError("Magnets must have Magnet Ends at their endpoints")
        elif any(segment.shape is DeviceModel.EndMagnet for segment in self[1:-1]):
            raise ValueError("Magnets may not have Magnet Ends in their middle")

    def __contains__(self, value: Any, /) -> bool:
        return value in self._segments

    @property
    def cost(self) -> int:
        return sum(segment.cost for segment in self)

    def count(self, value: Any) -> Literal[0, 1]:
        return 1 if value in self else 0

    def __eq__(self, other: Any, /) -> bool:
        return (
            self._segments == other._segments
            if isinstance(other, Magnet)
            else NotImplemented
        )

    @overload
    def __getitem__(self, index: SupportsIndex, /) -> MagnetSegment:
        pass

    @overload
    def __getitem__(self, index: slice, /) -> Sequence[MagnetSegment]:
        pass

    def __getitem__(
        self, index: SupportsIndex | slice, /
    ) -> MagnetSegment | Sequence[MagnetSegment]:
        return self._segments[index]

    def __hash__(self) -> int:
        return hash(self._segments)

    def index(
        self, value: Any, start: SupportsIndex = 0, stop: SupportsIndex = maxsize, /
    ) -> int:
        return self._segments.index(value, start, stop)

    def __iter__(self) -> Iterator[MagnetSegment]:
        return iter(self._segments)

    def __len__(self) -> int:
        return len(self._segments)

    def __repr__(self) -> str:
        return f"{type(self).__name__}({self._segments!r})"

    def __reversed__(self) -> Iterator[MagnetSegment]:
        return reversed(self._segments)

    @property
    def x_pos(self) -> float:
        """Positive is right, negative is left"""
        return self[-1].x_pos

    @property
    def x_rot(self) -> float:
        """Represented in degrees from 0 to 360
        Positive turns top face front, negative turns top face back
        """
        return self[-1].x_rot

    @property
    def y_pos(self) -> float:
        """Positive is up, negative is down"""
        return self[-1].y_pos

    @property
    def y_rot(self) -> float:
        """Represented in degrees from 0 to 360
        Positive turns front face right, negative turns front face left
        """
        return self[-1].y_rot

    @property
    def z_pos(self) -> float:
        """Positive is front, negative is back"""
        return self[-1].z_pos

    @property
    def z_rot(self) -> float:
        """Represented in degrees from 0 to 360
        Positive turns top face left, negative turns top face right
        """
        return self[-1].z_rot


class DashTunnel(BasePart):
    __slots__ = ("_shape",)

    _shape: Literal[DeviceModel.DashTunnelA, DeviceModel.DashTunnelB]

    def __init__(
        self,
        x_pos: float,
        y_pos: float,
        z_pos: float,
        x_rot: float,
        y_rot: float,
        z_rot: float,
        *,
        shape: Literal[DeviceModel.DashTunnelA, DeviceModel.DashTunnelB],
    ) -> None:
        super().__init__(x_pos, y_pos, z_pos, x_rot, y_rot, z_rot)
        self._shape = shape

    @property
    def cost(self) -> Literal[35, 100]:
        return _DASH_TUNNEL_COSTS[self.shape]

    def __eq__(self, other: Any, /) -> bool:
        return (
            (
                self.x_pos == other.x_pos
                and self.y_pos == other.y_pos
                and self.z_pos == other.z_pos
                and self.x_rot == other.x_rot
                and self.y_rot == other.y_rot
                and self.z_rot == other.z_rot
                and self.shape is other.shape
            )
            if isinstance(other, DashTunnel)
            else NotImplemented
        )

    def __hash__(self) -> int:
        return hash(
            (
                type(self),
                self.x_pos,
                self.y_pos,
                self.z_pos,
                self.x_rot,
                self.y_rot,
                self.z_rot,
                self.shape,
            )
        )

    def __repr__(self) -> str:
        return f"{type(self).__name__}({self.x_pos!r}, {self.y_pos!r}, {self.z_pos!r}, {self.x_rot!r}, {self.y_rot!r}, {self.z_rot!r}, shape={self.shape!r})"

    @property
    def shape(self) -> Literal[DeviceModel.DashTunnelA, DeviceModel.DashTunnelB]:
        return self._shape


class SeesawBlock(BasePart):
    __slots__ = ("_auto", "_shape")

    _auto: bool
    _shape: Literal[DeviceModel.SeesawLBlock, DeviceModel.SeesawIBlock]

    def __init__(
        self,
        x_pos: float,
        y_pos: float,
        z_pos: float,
        x_rot: float,
        y_rot: float,
        z_rot: float,
        *,
        auto: bool = False,
        shape: Literal[DeviceModel.SeesawLBlock, DeviceModel.SeesawIBlock],
    ) -> None:
        super().__init__(x_pos, y_pos, z_pos, x_rot, y_rot, z_rot)
        self._auto = auto
        self._shape = shape

    @property
    def auto(self) -> bool:
        return self._auto

    @property
    def cost(self) -> Literal[100]:
        return 100

    def __eq__(self, other: Any, /) -> bool:
        return (
            (
                self.x_pos == other.x_pos
                and self.y_pos == other.y_pos
                and self.z_pos == other.z_pos
                and self.x_rot == other.x_rot
                and self.y_rot == other.y_rot
                and self.z_rot == other.z_rot
                and self.auto is other.auto
                and self.shape is other.shape
            )
            if isinstance(other, SeesawBlock)
            else NotImplemented
        )

    def __hash__(self) -> int:
        return hash(
            (
                type(self),
                self.x_pos,
                self.y_pos,
                self.z_pos,
                self.x_rot,
                self.y_rot,
                self.z_rot,
                self.auto,
                self.shape,
            )
        )

    def __repr__(self) -> str:
        return (
            f"{type(self).__name__}({self.x_pos!r}, {self.y_pos!r}, {self.z_pos!r}, {self.x_rot!r}, {self.y_rot!r}, {self.z_rot!r}, auto={self.auto!r}, shape={self.shape!r})"
            if self.auto
            else f"{type(self).__name__}({self.x_pos!r}, {self.y_pos!r}, {self.z_pos!r}, {self.x_rot!r}, {self.y_rot!r}, {self.z_rot!r}, shape={self.shape!r})"
        )

    @property
    def shape(self) -> Literal[DeviceModel.SeesawLBlock, DeviceModel.SeesawIBlock]:
        return self._shape


class Cannon(BasePart):
    __slots__ = ()

    @property
    def cost(self) -> Literal[30]:
        return 30

    def __eq__(self, other: Any, /) -> bool:
        return (
            (
                self.x_pos == other.x_pos
                and self.y_pos == other.y_pos
                and self.z_pos == other.z_pos
                and self.x_rot == other.x_rot
                and self.y_rot == other.y_rot
                and self.z_rot == other.z_rot
            )
            if isinstance(other, Cannon)
            else NotImplemented
        )


class Drawbridge(BasePart):
    __slots__ = ()

    @property
    def cost(self) -> Literal[50]:
        return 50

    def __eq__(self, other: Any, /) -> bool:
        return (
            (
                self.x_pos == other.x_pos
                and self.y_pos == other.y_pos
                and self.z_pos == other.z_pos
                and self.x_rot == other.x_rot
                and self.y_rot == other.y_rot
                and self.z_rot == other.z_rot
            )
            if isinstance(other, Drawbridge)
            else NotImplemented
        )


class Turntable(FixedSpeedDevice):
    __slots__ = ()

    @property
    def cost(self) -> Literal[50]:
        return 50

    def __eq__(self, other: Any, /) -> bool:
        return (
            (
                self.x_pos == other.x_pos
                and self.y_pos == other.y_pos
                and self.z_pos == other.z_pos
                and self.x_rot == other.x_rot
                and self.y_rot == other.y_rot
                and self.z_rot == other.z_rot
                and self.speed is other.speed
            )
            if isinstance(other, Turntable)
            else NotImplemented
        )


class Bumper(BasePart):
    __slots__ = ("_powerful",)

    _powerful: bool

    def __init__(
        self,
        x_pos: float,
        y_pos: float,
        z_pos: float,
        x_rot: float,
        y_rot: float,
        z_rot: float,
        *,
        powerful: bool = False,
    ) -> None:
        super().__init__(x_pos, y_pos, z_pos, x_rot, y_rot, z_rot)
        self._powerful = powerful

    @property
    def cost(self) -> Literal[20]:
        return 20

    def __eq__(self, other: Any, /) -> bool:
        return (
            (
                self.x_pos == other.x_pos
                and self.y_pos == other.y_pos
                and self.z_pos == other.z_pos
                and self.x_rot == other.x_rot
                and self.y_rot == other.y_rot
                and self.z_rot == other.z_rot
                and self.powerful is other.powerful
            )
            if isinstance(other, Bumper)
            else NotImplemented
        )

    def __hash__(self) -> int:
        return hash(
            (
                type(self),
                self.x_pos,
                self.y_pos,
                self.z_pos,
                self.x_rot,
                self.y_rot,
                self.z_rot,
                self.powerful,
            )
        )

    @property
    def powerful(self) -> bool:
        return self._powerful

    def __repr__(self) -> str:
        return (
            f"{type(self).__name__}({self.x_pos!r}, {self.y_pos!r}, {self.z_pos!r}, {self.x_rot!r}, {self.y_rot!r}, {self.z_rot!r}, powerful={self.powerful!r})"
            if self.powerful
            else f"{type(self).__name__}({self.x_pos!r}, {self.y_pos!r}, {self.z_pos!r}, {self.x_rot!r}, {self.y_rot!r}, {self.z_rot!r})"
        )


class Thorn(BasePart):
    __slots__ = ()

    @property
    def cost(self) -> Literal[35]:
        return 35

    def __eq__(self, other: Any, /) -> bool:
        return (
            (
                self.x_pos == other.x_pos
                and self.y_pos == other.y_pos
                and self.z_pos == other.z_pos
                and self.x_rot == other.x_rot
                and self.y_rot == other.y_rot
                and self.z_rot == other.z_rot
            )
            if isinstance(other, Thorn)
            else NotImplemented
        )


class Gear(FixedSpeedDevice):
    __slots__ = ()

    @property
    def cost(self) -> Literal[50]:
        return 50

    def __eq__(self, other: Any, /) -> bool:
        return (
            (
                self.x_pos == other.x_pos
                and self.y_pos == other.y_pos
                and self.z_pos == other.z_pos
                and self.x_rot == other.x_rot
                and self.y_rot == other.y_rot
                and self.z_rot == other.z_rot
                and self.speed is other.speed
            )
            if isinstance(other, Gear)
            else NotImplemented
        )


class Fan(BasePart):
    __slots__ = ("_wind_pattern",)

    _wind_pattern: Literal[
        DeviceModel.Fan, DeviceModel.PowerfulFan, DeviceModel.TimerFan
    ]

    def __init__(
        self,
        x_pos: float,
        y_pos: float,
        z_pos: float,
        x_rot: float,
        y_rot: float,
        z_rot: float,
        *,
        wind_pattern: Literal[
            DeviceModel.Fan, DeviceModel.PowerfulFan, DeviceModel.TimerFan
        ] = DeviceModel.Fan,
    ) -> None:
        super().__init__(x_pos, y_pos, z_pos, x_rot, y_rot, z_rot)
        self._wind_pattern = wind_pattern

    @property
    def cost(self) -> Literal[50]:
        return 50

    def __eq__(self, other: Any, /) -> bool:
        return (
            (
                self.x_pos == other.x_pos
                and self.y_pos == other.y_pos
                and self.z_pos == other.z_pos
                and self.x_rot == other.x_rot
                and self.y_rot == other.y_rot
                and self.z_rot == other.z_rot
                and self.wind_pattern is other.wind_pattern
            )
            if isinstance(other, Fan)
            else NotImplemented
        )

    def __hash__(self) -> int:
        return hash(
            (
                type(self),
                self.x_pos,
                self.y_pos,
                self.z_pos,
                self.x_rot,
                self.y_rot,
                self.z_rot,
                self.wind_pattern,
            )
        )

    def __repr__(self) -> str:
        return (
            f"{type(self).__name__}({self.x_pos!r}, {self.y_pos!r}, {self.z_pos!r}, {self.x_rot!r}, {self.y_rot!r}, {self.z_rot!r}, wind_pattern={self.wind_pattern!r})"
            if self.wind_pattern is not DeviceModel.Fan
            else f"{type(self).__name__}({self.x_pos!r}, {self.y_pos!r}, {self.z_pos!r}, {self.x_rot!r}, {self.y_rot!r}, {self.z_rot!r})"
        )

    @property
    def wind_pattern(
        self,
    ) -> Literal[DeviceModel.Fan, DeviceModel.PowerfulFan, DeviceModel.TimerFan]:
        return self._wind_pattern


class Spring(BasePart):
    __slots__ = ()

    @property
    def cost(self) -> Literal[25]:
        return 25

    def __eq__(self, other: Any, /) -> bool:
        return (
            (
                self.x_pos == other.x_pos
                and self.y_pos == other.y_pos
                and self.z_pos == other.z_pos
                and self.x_rot == other.x_rot
                and self.y_rot == other.y_rot
                and self.z_rot == other.z_rot
            )
            if isinstance(other, Fan)
            else NotImplemented
        )


@unique
class MovementTiming(Enum):
    A = 23
    B = 39
    C = 55


class TimedDevice(BasePart, ABC):
    """Device Template for devices which can have one of three timings for their movements"""

    __slots__ = ("_timing",)

    _timing: MovementTiming

    def __init__(
        self,
        x_pos: float,
        y_pos: float,
        z_pos: float,
        x_rot: float,
        y_rot: float,
        z_rot: float,
        *,
        timing: MovementTiming,
    ) -> None:
        super().__init__(x_pos, y_pos, z_pos, x_rot, y_rot, z_rot)
        self._timing = timing

    def __hash__(self) -> int:
        return hash(
            (
                type(self),
                self.x_pos,
                self.y_pos,
                self.z_pos,
                self.x_rot,
                self.y_rot,
                self.z_rot,
                self.timing,
            )
        )

    def __repr__(self) -> str:
        return f"{type(self).__name__}({self.x_pos!r}, {self.y_pos!r}, {self.z_pos!r}, {self.x_rot!r}, {self.y_rot!r}, {self.z_rot!r}, timing={self.timing!r})"

    @property
    def timing(self) -> MovementTiming:
        return self._timing


class Punch(TimedDevice):
    __slots__ = ()

    @property
    def cost(self) -> Literal[30]:
        return 30

    def __eq__(self, other: Any, /) -> bool:
        return (
            (
                self.x_pos == other.x_pos
                and self.y_pos == other.y_pos
                and self.z_pos == other.z_pos
                and self.x_rot == other.x_rot
                and self.y_rot == other.y_rot
                and self.z_rot == other.z_rot
                and self.timing is other.timing
            )
            if isinstance(other, Punch)
            else NotImplemented
        )


class Press(TimedDevice):
    __slots__ = ()

    @property
    def cost(self) -> Literal[50]:
        return 50

    def __eq__(self, other: Any, /) -> bool:
        return (
            (
                self.x_pos == other.x_pos
                and self.y_pos == other.y_pos
                and self.z_pos == other.z_pos
                and self.x_rot == other.x_rot
                and self.y_rot == other.y_rot
                and self.z_rot == other.z_rot
                and self.timing is other.timing
            )
            if isinstance(other, Press)
            else NotImplemented
        )


class Scissors(TimedDevice):
    __slots__ = ()

    @property
    def cost(self) -> Literal[70]:
        return 70

    def __eq__(self, other: Any, /) -> bool:
        return (
            (
                self.x_pos == other.x_pos
                and self.y_pos == other.y_pos
                and self.z_pos == other.z_pos
                and self.x_rot == other.x_rot
                and self.y_rot == other.y_rot
                and self.z_rot == other.z_rot
                and self.timing is other.timing
            )
            if isinstance(other, Scissors)
            else NotImplemented
        )


class MagnifyingGlass(BasePart):
    __slots__ = ()

    @property
    def cost(self) -> Literal[200]:
        return 200

    def __eq__(self, other: Any, /) -> bool:
        return (
            (
                self.x_pos == other.x_pos
                and self.y_pos == other.y_pos
                and self.z_pos == other.z_pos
                and self.x_rot == other.x_rot
                and self.y_rot == other.y_rot
                and self.z_rot == other.z_rot
            )
            if isinstance(other, MagnifyingGlass)
            else NotImplemented
        )


class UpsideDownStageDevice(BasePart):
    __slots__ = ()

    @property
    def cost(self) -> Literal[50]:
        return 50

    def __eq__(self, other: Any, /) -> bool:
        return (
            (
                self.x_pos == other.x_pos
                and self.y_pos == other.y_pos
                and self.z_pos == other.z_pos
                and self.x_rot == other.x_rot
                and self.y_rot == other.y_rot
                and self.z_rot == other.z_rot
            )
            if isinstance(other, UpsideDownStageDevice)
            else NotImplemented
        )


class UpsideDownBall(BasePart):
    __slots__ = ()

    @property
    def cost(self) -> Literal[25]:
        return 25

    def __eq__(self, other: Any, /) -> bool:
        return (
            (
                self.x_pos == other.x_pos
                and self.y_pos == other.y_pos
                and self.z_pos == other.z_pos
                and self.x_rot == other.x_rot
                and self.y_rot == other.y_rot
                and self.z_rot == other.z_rot
            )
            if isinstance(other, UpsideDownBall)
            else NotImplemented
        )


class SizeTunnel(BasePart):
    __slots__ = ("_size",)

    _size: Literal[DeviceModel.SmallTunnel, DeviceModel.BigTunnel]

    def __init__(
        self,
        x_pos: float,
        y_pos: float,
        z_pos: float,
        x_rot: float,
        y_rot: float,
        z_rot: float,
        *,
        size: Literal[DeviceModel.SmallTunnel, DeviceModel.BigTunnel],
    ) -> None:
        super().__init__(x_pos, y_pos, z_pos, x_rot, y_rot, z_rot)
        self._size = size

    @property
    def cost(self) -> Literal[50]:
        return 50

    def __eq__(self, other: Any, /) -> bool:
        return (
            (
                self.x_pos == other.x_pos
                and self.y_pos == other.y_pos
                and self.z_pos == other.z_pos
                and self.x_rot == other.x_rot
                and self.y_rot == other.y_rot
                and self.z_rot == other.z_rot
                and self.size is other.size
            )
            if isinstance(other, SizeTunnel)
            else NotImplemented
        )

    def __hash__(self) -> int:
        return hash(
            (
                type(self),
                self.x_pos,
                self.y_pos,
                self.z_pos,
                self.x_rot,
                self.y_rot,
                self.z_rot,
                self.size,
            )
        )

    def __repr__(self) -> str:
        return f"{type(self).__name__}({self.x_pos!r}, {self.y_pos!r}, {self.z_pos!r}, {self.x_rot!r}, {self.y_rot!r}, {self.z_rot!r}, size={self.size!r})"

    @property
    def size(self) -> Literal[DeviceModel.SmallTunnel, DeviceModel.BigTunnel]:
        return self._size


class TrainTrack(BasePart):
    __slots__ = ("_shape",)

    _shape: Literal[
        DeviceModel.EndTracks,
        DeviceModel.LeftTracks,
        DeviceModel.RightTracks,
        DeviceModel.StraightTracks,
    ]

    def __init__(
        self,
        x_pos: float,
        y_pos: float,
        z_pos: float,
        x_rot: float,
        y_rot: float,
        z_rot: float,
        *,
        shape: Literal[
            DeviceModel.EndTracks,
            DeviceModel.LeftTracks,
            DeviceModel.RightTracks,
            DeviceModel.StraightTracks,
        ],
    ) -> None:
        super().__init__(x_pos, y_pos, z_pos, x_rot, y_rot, z_rot)
        self._shape = shape

    @property
    def cost(self) -> Literal[0, 20]:
        return 0 if self.shape is DeviceModel.EndTracks else 20

    def __eq__(self, other: Any, /) -> bool:
        return (
            (
                self.x_pos == other.x_pos
                and self.y_pos == other.y_pos
                and self.z_pos == other.z_pos
                and self.x_rot == other.x_rot
                and self.y_rot == other.y_rot
                and self.z_rot == other.z_rot
                and self.shape is other.shape
            )
            if isinstance(other, TrainTrack)
            else NotImplemented
        )

    def __hash__(self) -> int:
        return hash(
            (
                type(self),
                self.x_pos,
                self.y_pos,
                self.z_pos,
                self.x_rot,
                self.y_rot,
                self.z_rot,
                self.shape,
            )
        )

    def __repr__(self) -> str:
        return f"{type(self).__name__}({self.x_pos!r}, {self.y_pos!r}, {self.z_pos!r}, {self.x_rot!r}, {self.y_rot!r}, {self.z_rot!r}, shape={self.shape!r})"

    @property
    def shape(
        self,
    ) -> Literal[
        DeviceModel.EndTracks,
        DeviceModel.LeftTracks,
        DeviceModel.RightTracks,
        DeviceModel.StraightTracks,
    ]:
        return self._shape


class ToyTrain(BasePart, Sequence[TrainTrack]):
    __slots__ = ("_tracks",)

    _tracks: tuple[TrainTrack, ...]

    def __init__(
        self,
        x_pos: float,
        y_pos: float,
        z_pos: float,
        x_rot: float,
        y_rot: float,
        z_rot: float,
        *,
        tracks: Iterable[TrainTrack] = (),
    ) -> None:
        super().__init__(x_pos, y_pos, z_pos, x_rot, y_rot, z_rot)
        self._tracks = tuple(tracks)
        if len(self) < 2:
            raise ValueError("Toy Trains must contain at least 2 tracks")
        elif len(frozenset(self)) < len(self):
            raise ValueError("Toy Trains may not contain duplicate tracks")
        elif (
            self[0].shape is not DeviceModel.EndTracks
            or self[-1].shape is not DeviceModel.EndTracks
        ):
            raise ValueError("Toy Trains must have Track Ends at their endpoints")
        elif any(segment.shape is DeviceModel.EndTracks for segment in self[1:-1]):
            raise ValueError("Toy Trains may not have Track Ends in their middle")

    @property
    def cost(self) -> int:
        return 100 + sum(track.cost for track in self)

    def __contains__(self, value: Any, /) -> bool:
        return value in self._tracks

    def count(self, value: Any) -> Literal[0, 1]:
        return 1 if value in self else 0

    def __eq__(self, other: Any, /) -> bool:
        return (
            (
                self.x_pos == other.x_pos
                and self.y_pos == other.y_pos
                and self.z_pos == other.z_pos
                and self.x_rot == other.x_rot
                and self.y_rot == other.y_rot
                and self.z_rot == other.z_rot
                and self._tracks == other._tracks
            )
            if isinstance(other, ToyTrain)
            else NotImplemented
        )

    @overload
    def __getitem__(self, index: SupportsIndex, /) -> TrainTrack:
        pass

    @overload
    def __getitem__(self, index: slice, /) -> Sequence[TrainTrack]:
        pass

    def __getitem__(
        self, index: SupportsIndex | slice, /
    ) -> TrainTrack | Sequence[TrainTrack]:
        return self._tracks[index]

    def __hash__(self):
        return hash(
            (self.x_pos, self.y_pos, self.z_pos, self.x_rot, self.y_rot, self.z_rot)
            + self._tracks
        )

    def index(
        self, value: Any, start: SupportsIndex = 0, stop: SupportsIndex = maxsize, /
    ) -> int:
        return self._tracks.index(value, start, stop)

    def __iter__(self) -> Iterator[TrainTrack]:
        return iter(self._tracks)

    def __len__(self) -> int:
        return len(self._tracks)

    def __repr__(self) -> str:
        return f"{type(self).__name__}({self.x_pos!r}, {self.y_pos!r}, {self.z_pos!r}, {self.x_rot!r}, {self.y_rot!r}, {self.z_rot!r}, tracks={self._tracks!r})"

    def __reversed__(self) -> Iterator[TrainTrack]:
        return reversed(self._tracks)


class Warp(BasePart):
    __slots__ = (
        "_dest_x",
        "_dest_y",
        "_dest_z",
        "_return_dest_x",
        "_return_dest_y",
        "_return_dest_z",
        "_return_x_pos",
        "_return_x_rot",
        "_return_y_pos",
        "_return_y_rot",
        "_return_z_pos",
        "_return_z_rot",
    )

    _dest_x: float
    _dest_y: float
    _dest_z: float
    _return_dest_x: float
    _return_dest_y: float
    _return_dest_z: float
    _return_x_pos: float
    _return_x_rot: float
    _return_y_pos: float
    _return_y_rot: float
    _return_z_pos: float
    _return_z_rot: float

    def __init__(
        self,
        x_pos: float,
        y_pos: float,
        z_pos: float,
        x_rot: float,
        y_rot: float,
        z_rot: float,
        *,
        dest_x: float,
        dest_y: float,
        dest_z: float,
        return_x_pos: float,
        return_y_pos: float,
        return_z_pos: float,
        return_x_rot: float,
        return_y_rot: float,
        return_z_rot: float,
        return_dest_x: float,
        return_dest_y: float,
        return_dest_z: float,
    ) -> None:
        super().__init__(x_pos, y_pos, z_pos, x_rot, y_rot, z_rot)
        self._dest_x = dest_x
        self._dest_y = dest_y
        self._dest_z = dest_z
        self._return_dest_x = return_dest_x
        self._return_dest_y = return_dest_y
        self._return_dest_z = return_dest_z
        self._return_x_pos = return_x_pos
        self._return_x_rot = return_x_rot
        self._return_y_pos = return_y_pos
        self._return_y_rot = return_y_rot
        self._return_z_pos = return_z_pos
        self._return_z_rot = return_z_rot

    @property
    def cost(self) -> Literal[25]:
        return 25

    @property
    def dest_x(self) -> float:
        """Positive is right, negative is left"""
        return self._dest_x

    @property
    def dest_y(self) -> float:
        return self._dest_y

    @property
    def dest_z(self) -> float:
        """Positive is front, negative is back"""
        return self._dest_z

    def __eq__(self, other: Any, /) -> bool:
        return (
            (
                self.x_pos == other.x_pos
                and self.y_pos == other.y_pos
                and self.z_pos == other.z_pos
                and self.x_rot == other.x_rot
                and self.y_rot == other.y_rot
                and self.z_rot == other.z_rot
                and self.dest_x == other.dest_x
                and self.dest_y == other.dest_y
                and self.dest_z == other.dest_z
                and self.return_x_pos == other.return_x_pos
                and self.return_y_pos == other.return_y_pos
                and self.return_z_pos == other.return_z_pos
                and self.return_x_rot == other.return_x_rot
                and self.return_y_rot == other.return_y_rot
                and self.return_z_rot == other.return_z_rot
                and self.return_dest_x == other.return_dest_x
                and self.return_dest_y == other.return_dest_y
                and self.return_dest_z == other.return_dest_z
            )
            if isinstance(other, Warp)
            else NotImplemented
        )

    def __hash__(self) -> int:
        return hash(
            (
                type(self),
                self.x_pos,
                self.y_pos,
                self.z_pos,
                self.x_rot,
                self.y_rot,
                self.z_rot,
                self.dest_x,
                self.dest_y,
                self.dest_z,
                self.return_x_pos,
                self.return_y_pos,
                self.return_z_pos,
                self.return_x_rot,
                self.return_y_rot,
                self.return_z_rot,
                self.return_dest_x,
                self.return_dest_y,
                self.return_dest_z,
            )
        )

    def __repr__(self) -> str:
        return f"{type(self).__name__}({self.x_pos!r}, {self.y_pos!r}, {self.z_pos!r}, {self.x_rot!r}, {self.y_rot!r}, {self.z_rot!r}, dest_x={self.dest_x!r}, dest_y={self.dest_y!r}, dest_z={self.dest_z!r}, return_x_pos={self.return_x_pos}, return_y_pos={self.return_y_pos}, return_z_pos={self.return_z_pos}, return_x_rot={self.return_x_rot}, return_y_rot={self.return_y_rot}, return_z_rot={self.return_z_rot}, return_dest_x={self.return_dest_x}, return_dest_y={self.return_dest_y}, return_dest_z={self.return_dest_z})"

    @property
    def return_dest_x(self) -> float:
        """Positive is right, negative is left"""
        return self._return_dest_x

    @property
    def return_dest_y(self) -> float:
        return self._return_dest_y

    @property
    def return_dest_z(self) -> float:
        """Positive is front, negative is back"""
        return self._return_dest_z

    @property
    def return_x_pos(self) -> float:
        """Positive is right, negative is left"""
        return self._return_x_pos

    @property
    def return_x_rot(self) -> float:
        """Represented in degrees from 0 to 360
        Positive turns top face front, negative turns top face back
        """
        return self._return_x_rot

    @property
    def return_y_pos(self) -> float:
        """Positive is up, negative is down"""
        return self._return_y_pos

    @property
    def return_y_rot(self) -> float:
        """Represented in degrees from 0 to 360
        Positive turns front face right, negative turns front face left
        """
        return self._return_y_rot

    @property
    def return_z_pos(self) -> float:
        """Positive is front, negative is back"""
        return self._return_z_pos

    @property
    def return_z_rot(self) -> float:
        """Represented in degrees from 0 to 360
        Positive turns top face left, negative turns top face right
        """
        return self._return_z_rot


class BlinkingTile(TimedDevice):
    __slots__ = ()

    @property
    def cost(self) -> Literal[20]:
        return 20

    def __eq__(self, other: Any, /) -> bool:
        return (
            (
                self.x_pos == other.x_pos
                and self.y_pos == other.y_pos
                and self.z_pos == other.z_pos
                and self.x_rot == other.x_rot
                and self.y_rot == other.y_rot
                and self.z_rot == other.z_rot
                and self.timing is other.timing
            )
            if isinstance(other, BlinkingTile)
            else NotImplemented
        )


class MelodyTile(BasePart):
    __slots__ = ("_note",)

    _note: Literal[
        DeviceModel.MelodyTileLowG,
        DeviceModel.MelodyTileLowGSharp,
        DeviceModel.MelodyTileLowA,
        DeviceModel.MelodyTileLowASharp,
        DeviceModel.MelodyTileLowB,
        DeviceModel.MelodyTileC,
        DeviceModel.MelodyTileCSharp,
        DeviceModel.MelodyTileD,
        DeviceModel.MelodyTileDSharp,
        DeviceModel.MelodyTileE,
        DeviceModel.MelodyTileF,
        DeviceModel.MelodyTileFSharp,
        DeviceModel.MelodyTileG,
        DeviceModel.MelodyTileGSharp,
        DeviceModel.MelodyTileA,
        DeviceModel.MelodyTileASharp,
        DeviceModel.MelodyTileB,
        DeviceModel.MelodyTileHighC,
        DeviceModel.MelodyTileHighCSharp,
        DeviceModel.MelodyTileHighD,
        DeviceModel.MelodyTileHighDSharp,
        DeviceModel.MelodyTileHighE,
        DeviceModel.MelodyTileHighF,
        DeviceModel.MelodyTileHighFSharp,
        DeviceModel.MelodyTileHighG,
    ]

    def __init__(
        self,
        x_pos: float,
        y_pos: float,
        z_pos: float,
        x_rot: float,
        y_rot: float,
        z_rot: float,
        *,
        note: Literal[
            DeviceModel.MelodyTileLowG,
            DeviceModel.MelodyTileLowGSharp,
            DeviceModel.MelodyTileLowA,
            DeviceModel.MelodyTileLowASharp,
            DeviceModel.MelodyTileLowB,
            DeviceModel.MelodyTileC,
            DeviceModel.MelodyTileCSharp,
            DeviceModel.MelodyTileD,
            DeviceModel.MelodyTileDSharp,
            DeviceModel.MelodyTileE,
            DeviceModel.MelodyTileF,
            DeviceModel.MelodyTileFSharp,
            DeviceModel.MelodyTileG,
            DeviceModel.MelodyTileGSharp,
            DeviceModel.MelodyTileA,
            DeviceModel.MelodyTileASharp,
            DeviceModel.MelodyTileB,
            DeviceModel.MelodyTileHighC,
            DeviceModel.MelodyTileHighCSharp,
            DeviceModel.MelodyTileHighD,
            DeviceModel.MelodyTileHighDSharp,
            DeviceModel.MelodyTileHighE,
            DeviceModel.MelodyTileHighF,
            DeviceModel.MelodyTileHighFSharp,
            DeviceModel.MelodyTileHighG,
        ],
    ) -> None:
        super().__init__(x_pos, y_pos, z_pos, x_rot, y_rot, z_rot)
        self._note = note

    @property
    def cost(self) -> Literal[20]:
        return 20

    def __eq__(self, other: Any, /) -> bool:
        return (
            (
                self.x_pos == other.x_pos
                and self.y_pos == other.y_pos
                and self.z_pos == other.z_pos
                and self.x_rot == other.x_rot
                and self.y_rot == other.y_rot
                and self.z_rot == other.z_rot
                and self.note is other.note
            )
            if isinstance(other, MelodyTile)
            else NotImplemented
        )

    def __hash__(self) -> int:
        return hash(
            (
                type(self),
                self.x_pos,
                self.y_pos,
                self.z_pos,
                self.x_rot,
                self.y_rot,
                self.z_rot,
                self.note,
            )
        )

    @property
    def note(self) -> Literal[
        DeviceModel.MelodyTileLowG,
        DeviceModel.MelodyTileLowGSharp,
        DeviceModel.MelodyTileLowA,
        DeviceModel.MelodyTileLowASharp,
        DeviceModel.MelodyTileLowB,
        DeviceModel.MelodyTileC,
        DeviceModel.MelodyTileCSharp,
        DeviceModel.MelodyTileD,
        DeviceModel.MelodyTileDSharp,
        DeviceModel.MelodyTileE,
        DeviceModel.MelodyTileF,
        DeviceModel.MelodyTileFSharp,
        DeviceModel.MelodyTileG,
        DeviceModel.MelodyTileGSharp,
        DeviceModel.MelodyTileA,
        DeviceModel.MelodyTileASharp,
        DeviceModel.MelodyTileB,
        DeviceModel.MelodyTileHighC,
        DeviceModel.MelodyTileHighCSharp,
        DeviceModel.MelodyTileHighD,
        DeviceModel.MelodyTileHighDSharp,
        DeviceModel.MelodyTileHighE,
        DeviceModel.MelodyTileHighF,
        DeviceModel.MelodyTileHighFSharp,
        DeviceModel.MelodyTileHighG,
    ]:
        return self._note

    def __repr__(self) -> str:
        return f"{type(self).__name__}({self.x_pos!r}, {self.y_pos!r}, {self.z_pos!r}, {self.x_rot!r}, {self.y_rot!r}, {self.z_rot!r}, note={self.note!r})"


class TextBox(BasePart):
    __slots__ = ("_shape", "_text_id")

    _shape: Literal[DeviceModel.CubicTextBox, DeviceModel.WallTextBox]
    _text_id: int

    def __init__(
        self,
        x_pos: float,
        y_pos: float,
        z_pos: float,
        x_rot: float,
        y_rot: float,
        z_rot: float,
        *,
        shape: Literal[DeviceModel.CubicTextBox, DeviceModel.WallTextBox],
        text_id: SupportsIndex,
    ) -> None:
        super().__init__(x_pos, y_pos, z_pos, x_rot, y_rot, z_rot)
        self._shape = shape
        self._text_id = index(text_id)

    @property
    def cost(self) -> Literal[0]:
        return 0

    def __eq__(self, other: Any, /) -> bool:
        return (
            (
                self.x_pos == other.x_pos
                and self.y_pos == other.y_pos
                and self.z_pos == other.z_pos
                and self.x_rot == other.x_rot
                and self.y_rot == other.y_rot
                and self.z_rot == other.z_rot
                and self.shape is other.shape
                and self.text_id == other.text_id
            )
            if isinstance(other, TextBox)
            else NotImplemented
        )

    def __hash__(self) -> int:
        return hash(
            (
                type(self),
                self.x_pos,
                self.y_pos,
                self.z_pos,
                self.x_rot,
                self.y_rot,
                self.z_rot,
                self.shape,
                self.text_id,
            )
        )

    @property
    def shape(self) -> Literal[DeviceModel.CubicTextBox, DeviceModel.WallTextBox]:
        return self._shape

    @property
    def text_id(self) -> int:
        return self._text_id


class KororinCapsule(BasePart):
    __slots__ = ()

    @property
    def cost(self) -> Literal[0]:
        return 0

    def __eq__(self, other: Any, /) -> bool:
        return (
            (
                self.x_pos == other.x_pos
                and self.y_pos == other.y_pos
                and self.z_pos == other.z_pos
                and self.x_rot == other.x_rot
                and self.y_rot == other.y_rot
                and self.z_rot == other.z_rot
            )
            if isinstance(other, KororinCapsule)
            else NotImplemented
        )


class GreenCrystal(BasePart):
    __slots__ = ()

    @property
    def cost(self) -> Literal[0]:
        return 0

    def __eq__(self, other: Any, /) -> bool:
        return (
            (
                self.x_pos == other.x_pos
                and self.y_pos == other.y_pos
                and self.z_pos == other.z_pos
                and self.x_rot == other.x_rot
                and self.y_rot == other.y_rot
                and self.z_rot == other.z_rot
            )
            if isinstance(other, GreenCrystal)
            else NotImplemented
        )


class Ant(BasePart):
    __slots__ = ()

    @property
    def cost(self) -> Literal[0]:
        return 0

    def __eq__(self, other: Any, /) -> bool:
        return (
            (
                self.x_pos == other.x_pos
                and self.y_pos == other.y_pos
                and self.z_pos == other.z_pos
                and self.x_rot == other.x_rot
                and self.y_rot == other.y_rot
                and self.z_rot == other.z_rot
            )
            if isinstance(other, Ant)
            else NotImplemented
        )
