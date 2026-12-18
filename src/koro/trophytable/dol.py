from collections.abc import Buffer, Mapping, MutableMapping, Sequence
from datetime import timedelta
from io import BufferedRandom
from itertools import chain, count, product
from os import SEEK_END
from struct import Struct
from typing import TYPE_CHECKING, Any, Final, Literal, Optional, overload

from .. import StageID
from . import TrophyRow

if TYPE_CHECKING:
    from _typeshed import FileDescriptorOrPath, ReadableBuffer, WriteableBuffer
else:
    FileDescriptorOrPath = Any
    ReadableBuffer = Any
    WriteableBuffer = Any

__all__: Final[Sequence[str]] = (
    "dump",
    "dumps",
    "load",
    "loads",
    "main_segment",
    "ntsc_addresses",
    "pal_addresses",
    "survival_segment",
)

main_segment: Final[Sequence[StageID]] = tuple(
    chain(
        (
            StageID(region, number, StageID.Difficulty.NORMAL)
            for region, number in chain.from_iterable(
                ((region, number) for number in range(1, region.num_stages + 1))
                for region in (
                    StageID.Region.THE_EMPTY_LOT,
                    StageID.Region.NEIGHBORS_HOUSE,
                    StageID.Region.SIZZLIN_DESERT,
                    StageID.Region.CHILL_MOUNTAIN,
                    StageID.Region.OCEAN_TREASURE,
                    StageID.Region.SPACE_STATION,
                    StageID.Region.STUMP_TEMPLE,
                )
            )
        ),
        (
            StageID(region, number)
            for region, number in product(
                (
                    StageID.Region.CANDY_ISLAND,
                    StageID.Region.HAUNTED_HOUSE,
                    StageID.Region.HAUNTED_HOUSE_DARKNESS,
                    StageID.Region.CITY,
                    StageID.Region.NIGHT_CITY,
                ),
                range(1, 11),
            )
        ),
        (
            StageID(region, number, difficulty)
            for difficulty, (region, number) in product(
                (StageID.Difficulty.EASY, StageID.Difficulty.HARD),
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
                    )
                ),
            )
        ),
        (
            StageID(StageID.Region.CANDY_ISLAND_2, number)
            for number in range(1, StageID.Region.CANDY_ISLAND_2.num_stages + 1)
        ),
    )
)
survival_segment: Final[Sequence[StageID]] = tuple(
    StageID(StageID.Region.SURVIVAL, number, difficulty)
    for difficulty, number in product(
        (
            StageID.Difficulty.NORMAL,
            StageID.Difficulty.EASY,
            StageID.Difficulty.HARD,
        ),
        range(1, StageID.Region.SURVIVAL.num_stages + 1),
    )
)
pal_addresses: Final[Mapping[int, Sequence[StageID]]] = frozendict(
    {
        0x3EB9C8: main_segment,
        0x3EF968: survival_segment,
        0x3F1AA8: tuple(
            StageID(StageID.Region.WII_BALANCE_BOARD, number)
            for number in range(1, 101)
        ),
    }
)
ntsc_addresses: Final[Mapping[int, Sequence[StageID]]] = frozendict(
    {
        0x3EB728: main_segment,
        0x3EF6C8: survival_segment,
        0x3F1808: tuple(
            StageID(StageID.Region.WII_BALANCE_BOARD, number) for number in range(1, 31)
        ),
    }
)

_4I: Final[Struct] = Struct(">IIII")
_LENGTH_TO_ADDRESSES: Final[Mapping[int, Mapping[int, Sequence[StageID]]]] = frozendict(
    {4664896: pal_addresses, 4643840: ntsc_addresses}
)


def dump(
    obj: Mapping[StageID, TrophyRow], file: BufferedRandom | FileDescriptorOrPath
) -> None:
    if not isinstance(file, BufferedRandom):
        with open(file, "r+b") as f:
            dump(obj, f)
            return
    try:
        addresses: Final[Mapping[int, Sequence[StageID]]] = _LENGTH_TO_ADDRESSES[
            file.seek(0, SEEK_END)
        ]
    except KeyError:
        raise ValueError("Could not recognize DOL region.")
    for address, rows in addresses.items():
        segment: bytearray
        if obj.keys() >= frozenset(rows):
            segment = bytearray(len(rows) * 16)
        else:
            file.seek(address)
            segment = bytearray(file.read(len(rows) * 16))
        for offset, row in zip(count(step=16), rows):
            content: TrophyRow
            try:
                content = obj[row]
            except KeyError:
                continue
            _4I.pack_into(
                segment,
                offset,
                *(time // timedelta(milliseconds=1) for time in reversed(content)),
            )
        file.seek(address)
        file.write(segment)


@overload
def dumps(
    obj: Mapping[StageID, TrophyRow],
    template: ReadableBuffer,
    *,
    in_place: Literal[False] = False,
) -> bytes:
    pass


@overload
def dumps(
    obj: Mapping[StageID, TrophyRow],
    template: WriteableBuffer,
    *,
    in_place: Literal[True],
) -> None:
    pass


def dumps(
    obj: Mapping[StageID, TrophyRow], template: Buffer, *, in_place: bool = False
) -> Optional[bytes]:
    if in_place:
        try:
            addresses: Final[Mapping[int, Sequence[StageID]]] = _LENGTH_TO_ADDRESSES[
                memoryview(template).nbytes
            ]
        except KeyError:
            raise ValueError("Could not recognize DOL region.")
        for offset, row in chain.from_iterable(
            zip(count(address, 16), rows) for address, rows in addresses.items()
        ):
            content: TrophyRow
            try:
                content = obj[row]
            except KeyError:
                continue
            _4I.pack_into(
                template,
                offset,
                *(time // timedelta(milliseconds=1) for time in reversed(content)),
            )
        return None
    else:
        ret: Final[bytearray] = bytearray(template)
        dumps(obj, ret, in_place=True)
        return bytes(ret)


def load(file: BufferedRandom | FileDescriptorOrPath) -> Mapping[StageID, TrophyRow]:
    if not isinstance(file, BufferedRandom):
        with open(file, "r+b") as f:
            return load(f)
    try:
        addresses: Final[Mapping[int, Sequence[StageID]]] = _LENGTH_TO_ADDRESSES[
            file.seek(0, SEEK_END)
        ]
    except KeyError:
        raise ValueError("Could not recognize DOL region.")
    ret: MutableMapping[StageID, TrophyRow] = {}
    for address, rows in addresses.items():
        file.seek(address)
        ret.update(
            {
                stage_id: TrophyRow(
                    *(timedelta(milliseconds=time) for time in reversed(data))
                )
                for stage_id, data in zip(
                    rows, _4I.iter_unpack(file.read(len(rows) * 16)), strict=True
                )
            }
        )
    return frozendict(ret)


def loads(data: ReadableBuffer, /) -> Mapping[StageID, TrophyRow]:
    try:
        addresses: Final[Mapping[int, Sequence[StageID]]] = _LENGTH_TO_ADDRESSES[
            memoryview(data).nbytes
        ]
    except KeyError:
        raise ValueError("Could not recognize DOL region.")
    ret: MutableMapping[StageID, TrophyRow] = {}
    for offset, row in chain.from_iterable(
        zip(count(address, 16), rows) for address, rows in addresses.items()
    ):
        ret[row] = TrophyRow(
            *(
                timedelta(milliseconds=time)
                for time in reversed(_4I.unpack_from(data, offset))
            )
        )
    return frozendict(ret)
