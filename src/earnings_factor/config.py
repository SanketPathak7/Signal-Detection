from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class ProjectPaths:
    root: Path

    @property
    def data_dir(self) -> Path:
        return self.root / "data"

    @property
    def raw_dir(self) -> Path:
        return self.data_dir / "raw"

    @property
    def intermediate_dir(self) -> Path:
        return self.data_dir / "intermediate"

    @property
    def features_dir(self) -> Path:
        return self.data_dir / "features"

    @property
    def market_dir(self) -> Path:
        return self.data_dir / "market"

    @property
    def outputs_dir(self) -> Path:
        return self.root / "outputs"

    @property
    def db_path(self) -> Path:
        return self.outputs_dir / "factor.duckdb"

    def ensure(self) -> None:
        for p in [
            self.raw_dir,
            self.intermediate_dir,
            self.features_dir,
            self.market_dir,
            self.outputs_dir,
        ]:
            p.mkdir(parents=True, exist_ok=True)


def get_paths() -> ProjectPaths:
    root = Path(__file__).resolve().parents[2]
    paths = ProjectPaths(root=root)
    paths.ensure()
    return paths
