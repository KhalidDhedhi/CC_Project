from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class Quad:
    op: str
    arg1: str | None
    arg2: str | None
    out: str | None


@dataclass
class IRBundle:
    quads: list[Quad] = field(default_factory=list)
