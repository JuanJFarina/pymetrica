import json

from pydantic import BaseModel

from pymetrica.models import Metric, NonNegativeInt, Results
from pymetrica.utils.settings import Config


class LayerArchitectureHealth(BaseModel):
    size_klloc: float
    instability: float
    dependencies: list[str]


class ArchitectureHealthResults(Results):
    layers: dict[str, LayerArchitectureHealth]

    @property
    def dict_(self) -> dict[str, object]:
        return {
            layer: stats.model_dump()
            for layer, stats in self.layers.items()
            if layer != "root"
        }

    @property
    def json_(self) -> str:
        return json.dumps(self.dict_)


class ArchitectureHealthMetric(Metric[ArchitectureHealthResults]):
    exit_code: NonNegativeInt = 32

    @property
    def summary(self) -> str:
        summary = "\nArchitecture Health:\n"
        for layer, stats in self.results.layers.items():
            if layer == "root":
                continue
            dependencies = ", ".join(stats.dependencies) or "none"
            summary += (
                f"  Layer {layer}:\n"
                f"    Size: {stats.size_klloc:.1f} kLLOC\n"
                f"    Instability: {stats.instability}\n"
                f"    Dependencies: {dependencies}\n"
            )
        return summary

    @property
    def fail_message(self) -> str:
        violations = self._dependency_violations()

        violations_items = violations.items()

        if not violations_items:
            return (
                ("-" * 30) + " NO LAYER DEPENDENCIES VIOLATIONS " + ("-" * 30) + "\n\n"
            )

        message = ("-" * 30) + " LAYER DEPENDENCIES VIOLATIONS " + ("-" * 30) + "\n\n"
        for layer, dependencies in violations.items():
            allowed = Config.allowed_layer_dependencies[layer]
            message += (
                f"Layer '{layer}' depends on disallowed layers: "
                f"{', '.join(dependencies)}. "
                f"Allowed dependencies: {', '.join(allowed) or 'none'}.\n"
            )
        return message

    def exceeds_threshold(self, audit: bool = False) -> bool:
        return audit or bool(self._dependency_violations())

    def _dependency_violations(self) -> dict[str, list[str]]:
        violations = dict[str, list[str]]()
        for layer, allowed_dependencies in Config.allowed_layer_dependencies.items():
            stats = self.results.layers.get(layer)
            if stats is None:
                continue
            unexpected = sorted(set(stats.dependencies) - set(allowed_dependencies))
            if unexpected:
                violations[layer] = unexpected
        return violations
