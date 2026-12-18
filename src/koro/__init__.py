from collections.abc import Iterator, Mapping, MutableMapping, Sequence
from enum import Enum, auto, unique
from itertools import chain, product
from operator import index
from typing import Final, Optional, SupportsIndex, final

__all__: Final[Sequence[str]] = (
    "Ant",
    "BasePart",
    "BinSlot",
    "BlinkingTile",
    "Bumper",
    "Cannon",
    "ConveyorBelt",
    "DashTunnel",
    "DecorationModel",
    "DeviceModel",
    "Drawbridge",
    "EditUser",
    "Fan",
    "FileSlot",
    "FixedSpeedDevice",
    "Gear",
    "Goal",
    "GreenCrystal",
    "KororinCapsule",
    "Magnet",
    "MagnetSegment",
    "MagnifyingGlass",
    "MelodyTile",
    "Model",
    "MovingCurve",
    "MovingTile",
    "Part",
    "PartModel",
    "Press",
    "ProgressMarker",
    "Punch",
    "SaveSlot",
    "Scissors",
    "SeesawBlock",
    "SizeTunnel",
    "SlidingTile",
    "Slot",
    "Spring",
    "Stage",
    "StageID",
    "Start",
    "Theme",
    "Thorn",
    "TimedDevice",
    "ToyTrain",
    "TrainTrack",
    "TrophyRow",
    "Turntable",
    "UpsideDownBall",
    "UpsideDownStageDevice",
    "Warp",
    "XmlSlot",
    "dol",
)


class _StageIDType(type):
    def __contains__(cls, other, /) -> bool:
        return isinstance(other, cls)

    def __iter__(cls) -> Iterator[StageID]:
        return iter(_STAGE_IDS.values())

    def __len__(cls) -> int:
        return len(_STAGE_IDS)


@final
class StageID(metaclass=_StageIDType):
    @unique
    class Difficulty(Enum):
        EASY = auto()
        NORMAL = auto()
        HARD = auto()

    @unique
    class Region(Enum):
        THE_EMPTY_LOT = auto()
        NEIGHBORS_HOUSE = auto()
        SIZZLIN_DESERT = auto()
        CHILL_MOUNTAIN = auto()
        OCEAN_TREASURE = auto()
        SPACE_STATION = auto()
        STUMP_TEMPLE = auto()
        CANDY_ISLAND = auto()
        CANDY_ISLAND_2 = auto()
        HAUNTED_HOUSE = auto()
        HAUNTED_HOUSE_DARKNESS = auto()
        CITY = auto()
        NIGHT_CITY = auto()
        TUTORIAL = auto()
        WII_BALANCE_BOARD = auto()
        RANKING_STAGE = auto()
        ORIGINAL = auto()
        FRIEND = auto()
        HUDSON = auto()
        SURVIVAL = auto()

        @property
        def num_stages(self) -> int:
            return _STAGES_PER_REGION[self]

    __slots__ = ("_difficulty", "_number", "_region")
    __match_args__ = ("region", "number", "difficulty")

    _difficulty: Optional[Difficulty]
    _number: int
    _region: Region

    def __new__(
        self,
        region: Region,
        number: SupportsIndex,
        difficulty: Optional[Difficulty] = None,
        /,
    ) -> StageID:
        difficulty_expected: Final[bool] = region in _REGIONS_WITH_DIFFICULTY
        if difficulty_expected and difficulty is None:
            raise ValueError(f"{region} requires a difficulty")
        elif not difficulty_expected and difficulty is not None:
            raise ValueError(f"{region} does not support difficulties")
        number = index(number)
        if number <= 0:
            raise ValueError(f"stage number must be positive")
        elif number > region.num_stages:
            raise ValueError(
                f"{region} has only {region.num_stages} stages (stage {number} specified)"
            )
        return _STAGE_IDS[region, number, difficulty]

    @property
    def difficulty(self) -> Optional[Difficulty]:
        return self._difficulty

    def __hash__(self) -> int:
        return hash((self.region, self.number, self.difficulty))

    @property
    def number(self) -> int:
        return self._number

    @property
    def region(self) -> Region:
        return self._region

    def __repr__(self) -> str:
        return f"{type(self).__name__}({self.region!r}, {self.number!r}, {self.difficulty!r})"

    def __str__(self) -> str:
        return (
            f"Survival: {_SURVIVAL_STAGE_NAMES[self.number - 1]}{_DIFFICULTY_STRINGS[self.difficulty]}"
            if self.region is self.Region.SURVIVAL
            else f"{_REGION_NAMES[self.region]} {self.number:02}{_DIFFICULTY_STRINGS[self.difficulty]}"
        )


_DIFFICULTY_STRINGS: Final[Mapping[Optional[StageID.Difficulty], str]] = frozendict(
    {
        StageID.Difficulty.EASY: " (Easy)",
        StageID.Difficulty.NORMAL: " (Normal)",
        StageID.Difficulty.HARD: " (Hard)",
        None: "",
    }
)
_REGION_NAMES: Final[Mapping[StageID.Region, str]] = frozendict(
    {
        StageID.Region.THE_EMPTY_LOT: "The Empty Lot",
        StageID.Region.NEIGHBORS_HOUSE: "Neighbor's House",
        StageID.Region.SIZZLIN_DESERT: "Sizzlin' Desert",
        StageID.Region.CHILL_MOUNTAIN: "Chill Mountain",
        StageID.Region.OCEAN_TREASURE: "Ocean Treasure",
        StageID.Region.SPACE_STATION: "Space Station",
        StageID.Region.STUMP_TEMPLE: "Stump Temple",
        StageID.Region.CANDY_ISLAND: "Candy Island",
        StageID.Region.CANDY_ISLAND_2: "Candy Island 2",
        StageID.Region.HAUNTED_HOUSE: "Haunted House",
        StageID.Region.HAUNTED_HOUSE_DARKNESS: "Haunted House Darkness",
        StageID.Region.CITY: "City",
        StageID.Region.NIGHT_CITY: "Night City",
        StageID.Region.TUTORIAL: "Tutorial",
        StageID.Region.WII_BALANCE_BOARD: "Wii Balance Board",
        StageID.Region.RANKING_STAGE: "Ranking Stage",
        StageID.Region.ORIGINAL: "Original",
        StageID.Region.FRIEND: "Friend",
        StageID.Region.HUDSON: "Hudson",
    }
)
_STAGES_PER_REGION: Final[Mapping[StageID.Region, int]] = frozendict(
    {
        StageID.Region.THE_EMPTY_LOT: 11,
        StageID.Region.NEIGHBORS_HOUSE: 11,
        StageID.Region.SIZZLIN_DESERT: 11,
        StageID.Region.CHILL_MOUNTAIN: 11,
        StageID.Region.OCEAN_TREASURE: 11,
        StageID.Region.SPACE_STATION: 11,
        StageID.Region.STUMP_TEMPLE: 10,
        StageID.Region.CANDY_ISLAND: 10,
        StageID.Region.CANDY_ISLAND_2: 10,
        StageID.Region.HAUNTED_HOUSE: 10,
        StageID.Region.HAUNTED_HOUSE_DARKNESS: 10,
        StageID.Region.CITY: 10,
        StageID.Region.NIGHT_CITY: 10,
        StageID.Region.TUTORIAL: 10,
        StageID.Region.WII_BALANCE_BOARD: 100,
        StageID.Region.RANKING_STAGE: 10,
        StageID.Region.ORIGINAL: 20,
        StageID.Region.FRIEND: 20,
        StageID.Region.HUDSON: 20,
        StageID.Region.SURVIVAL: 8,
    }
)
_SURVIVAL_STAGE_NAMES: Final[Sequence[str]] = (
    "The Empty Lot",
    "Neighbor's House",
    "Sizzlin' Desert",
    "Chill Mountain",
    "Ocean Treasure",
    "Space Station",
    "Stump Temple",
    "All",
)

temp_members: MutableMapping[
    tuple[StageID.Region, int, Optional[StageID.Difficulty]], StageID
] = {}
for difficulty, (region, number) in chain(
    product(
        (StageID.Difficulty.EASY, StageID.Difficulty.NORMAL, StageID.Difficulty.HARD),
        chain.from_iterable(
            ((region, number) for number in range(1, region.num_stages + 1))
            for region in (
                StageID.Region.THE_EMPTY_LOT,
                StageID.Region.NEIGHBORS_HOUSE,
                StageID.Region.SIZZLIN_DESERT,
                StageID.Region.CHILL_MOUNTAIN,
                StageID.Region.OCEAN_TREASURE,
                StageID.Region.SPACE_STATION,
                StageID.Region.STUMP_TEMPLE,
                StageID.Region.SURVIVAL,
            )
        ),
    ),
    chain.from_iterable(
        ((None, (region, number)) for number in range(1, region.num_stages + 1))
        for region in (
            StageID.Region.CANDY_ISLAND,
            StageID.Region.CANDY_ISLAND_2,
            StageID.Region.HAUNTED_HOUSE,
            StageID.Region.HAUNTED_HOUSE_DARKNESS,
            StageID.Region.CITY,
            StageID.Region.NIGHT_CITY,
            StageID.Region.TUTORIAL,
            StageID.Region.WII_BALANCE_BOARD,
            StageID.Region.RANKING_STAGE,
            StageID.Region.ORIGINAL,
            StageID.Region.FRIEND,
            StageID.Region.HUDSON,
        )
    ),
):
    new: StageID = object.__new__(StageID)
    new._region = region
    new._number = number
    new._difficulty = difficulty
    temp_members[region, number, difficulty] = new
_STAGE_IDS: Final[
    Mapping[tuple[StageID.Region, int, Optional[StageID.Difficulty]], StageID]
] = frozendict(temp_members)
del temp_members

from .slot import *
from .slot.bin import *
from .slot.bin import _REGIONS_WITH_DIFFICULTY
from .slot.file import *
from .slot.save import *
from .slot.xml import *
from .stage import *
from .stage.model import *
from .stage.part import *
from .trophytable import *
from .trophytable import dol
