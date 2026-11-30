from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field

from pymetrica.utils import stable_hash


class Abstraction(BaseModel):
    hash: str = Field(default="")
    name: str
    depth_level: int
    parent_container_name: str | None


class Dependency(BaseModel):
    target: str
    weight: int


class Component(Abstraction):
    concrete_modules: list[str] = Field(default_factory=list)
    dependencies: list[Dependency] = Field(default_factory=list)
    lloc_number: int = 0

    def model_post_init(self, _context: Any, /) -> None:
        if not self.hash:
            self.hash = stable_hash("component", self.name)


class Container(Abstraction):
    concrete_packages: list[str]
    childs: list[Component | Container] = Field(default_factory=list)

    def model_post_init(self, _context: Any, /) -> None:
        if not self.hash:
            self.hash = stable_hash("container", self.name)
