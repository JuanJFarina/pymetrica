from pydantic import BaseModel


class Node(BaseModel):
    name: str
    dependencies: list[str]
    code_hash: str = ""
    lloc_number: int = 0


class Edge(BaseModel):
    source: str
    target: str
    weight: int


class Graph(BaseModel):
    nodes: list[Node]
    edges: list[Edge]
