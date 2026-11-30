from collections import Counter
from dataclasses import dataclass
from pathlib import Path

from pymetrica.models import Code, Codebase, Container, Graph, MetricCalculator

from .architecture_builder import from_graph_to_architecture
from .architecture_health_metric import (
    ArchitectureHealthMetric,
    ArchitectureHealthResults,
    LayerArchitectureHealth,
)
from .diagram_generator import create_diagram
from .graph_builder import create_graph, filepath_to_module_name

Layer = str
Files = list[Code]


@dataclass(frozen=True)
class ArchitectureAnalysis:
    graph: Graph
    metric: ArchitectureHealthMetric
    architecture: Container | None = None
    diagram: str | None = None


class ArchitectureHealthCalculator(MetricCalculator[ArchitectureHealthResults]):
    def calculate_metric(self, codebase: Codebase) -> ArchitectureHealthMetric:
        return self.analyze(codebase).metric

    def analyze(
        self,
        codebase: Codebase,
        *,
        generate_diagram: bool = False,
        max_container_levels: int = 1,
        group_deps_to_container: bool = False,
        diagram_filename: str | None = None,
    ) -> ArchitectureAnalysis:
        graph = create_graph(codebase)
        metric = self._calculate_metric(codebase, graph)
        if not generate_diagram:
            return ArchitectureAnalysis(graph=graph, metric=metric)

        architecture = from_graph_to_architecture(
            graph,
            max_container_levels,
            group_deps_to_container,
        )
        diagram = create_diagram(architecture, filename=diagram_filename)
        return ArchitectureAnalysis(
            graph=graph,
            metric=metric,
            architecture=architecture,
            diagram=diagram,
        )

    def _calculate_metric(  # pylint: disable=too-many-locals
        self,
        codebase: Codebase,
        graph: Graph,
    ) -> ArchitectureHealthMetric:
        files_by_layer: dict[Layer, Files] = codebase.layers.copy()
        files_by_layer[codebase.root_folder_path] = codebase.root_files
        layer_names = {
            path: ("root" if path == codebase.root_folder_path else Path(path).name)
            for path in files_by_layer
        }
        module_layers = {
            filepath_to_module_name(code.filepath, codebase.root_folder_path): (
                layer_names[path]
            )
            for path, files in files_by_layer.items()
            for code in files
        }
        dependencies = {layer: set[str]() for layer in layer_names.values()}
        layer_lloc = Counter[str]()
        active_layers = set[str]()
        afferent_coupling = Counter[str]()
        efferent_coupling = Counter[str]()
        for node in graph.nodes:
            layer = module_layers.get(node.name)
            if layer is not None:
                active_layers.add(layer)
                layer_lloc[layer] += node.lloc_number

        for edge in graph.edges:
            source_layer = module_layers.get(edge.source)
            target_layer = module_layers.get(edge.target)
            if (
                source_layer is not None
                and target_layer is not None
                and source_layer != target_layer
            ):
                active_layers.update((source_layer, target_layer))
                dependencies[source_layer].add(target_layer)
                efferent_coupling[source_layer] += edge.weight
                afferent_coupling[target_layer] += edge.weight

        layers = {
            layer_names[path]: LayerArchitectureHealth(
                size_klloc=layer_lloc[layer_names[path]] / 1000,
                instability=self._calculate_instability(
                    layer_names[path],
                    afferent_coupling,
                    efferent_coupling,
                ),
                dependencies=sorted(dependencies[layer_names[path]]),
            )
            for path in files_by_layer
            if layer_names[path] in active_layers
        }

        return ArchitectureHealthMetric(
            name="Architecture Health",
            description=(
                "Architecture Health summarizes each layer's size, instability, "
                "and outgoing dependencies."
            ),
            results=ArchitectureHealthResults(layers=layers),
        )

    @staticmethod
    def _calculate_instability(
        layer: str,
        afferent_coupling: Counter[str],
        efferent_coupling: Counter[str],
    ) -> float:
        incoming = afferent_coupling[layer]
        outgoing = efferent_coupling[layer]
        total = incoming + outgoing
        return outgoing / total if total else 0.0
