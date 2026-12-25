"""
Copyright (c) 2026, James Parkes
All rights reserved.
Licensed under the BSD 3-Clause License.
See LICENSE.md for full license information.
"""


import json
import os
from abc import ABC, abstractmethod
from dataclasses import dataclass
from pathlib import Path


import xarray as xr
from dotenv import load_dotenv
from osgeo import ogr


from mepc.include.console import Console



MIN_LONGITUDE, MAX_LONGITUDE = -180.0, 180.0
MIN_LATITUDE, MAX_LATITUDE = -90.0, 90.0



@dataclass
class DatasetMetadata:
    provider: str
    dataset_id: str
    parameter: str
    variables: list[str]
    available_bounds: list[tuple[float, float, float, float]]
    product_id: str | None = None
    dataset_version: str | None = None
    dataset_part: str | None = None



class MEPCProviderAdapter(ABC):


    def __init__(self):
        root = Path(os.environ["PIXI_PROJECT_ROOT"])

        load_dotenv(root / ".env")

        registry = os.getenv("MEPC_PARAMETER_REGISTRY")

        if not registry:
            Console.quit("MEPC_PARAMETER_REGISTRY is not defined in .env")

        registry_path = root / registry

        if not registry_path.is_file():
            Console.quit(f"Parameter registry not found: {registry_path}")

        try:
            with registry_path.open(encoding="utf-8") as file:
                self.registry = json.load(file)

        except json.JSONDecodeError:
            Console.quit(f"Invalid parameter registry JSON: {registry_path}")

        Console.info(f"Loaded parameter registry: {registry_path}")


    @staticmethod
    def _validate_bounds(bounds: tuple[float, float, float, float]) -> None:
        """Validate WGS84 bounds ordered west, south, east, north."""

        west, south, east, north = bounds

        if not (MIN_LONGITUDE <= west < east <= MAX_LONGITUDE):
            Console.quit("Invalid longitude bounds")

        if not (MIN_LATITUDE <= south < north <= MAX_LATITUDE):
            Console.quit("Invalid latitude bounds")


    @staticmethod
    def _polygon(bounds: tuple[float, float, float, float]) -> ogr.Geometry:
        """Construct an OGR polygon from WGS84 bounds."""

        west, south, east, north = bounds

        ring = ogr.Geometry(ogr.wkbLinearRing)

        for x, y in [(west, south), (east, south),
                     (east, north), (west, north), (west, south)]:
            ring.AddPoint_2D(x, y)

        polygon = ogr.Geometry(ogr.wkbPolygon)
        polygon.AddGeometry(ring)

        return polygon


    @classmethod
    def _intersects(cls,
                    requested: tuple[float, float, float, float],
                    available: tuple[float, float, float, float]) -> bool:
        """Check whether two WGS84 bounding boxes intersect."""

        cls._validate_bounds(requested)
        cls._validate_bounds(available)

        return bool(cls._polygon(requested).Intersects(cls._polygon(available)))


    def _candidates(self, parameter: str, provider: str) -> set[str]:
        """Return configured variable identifiers for a provider."""

        if parameter not in self.registry:
            Console.quit(f"Unknown parameter: {parameter}")

        mapping = self.registry[parameter]["providers"].get(provider)

        return set(mapping["variables"]) if mapping else set()


    @abstractmethod
    def discover(self,
                 parameter: str,
                 bounds:    tuple[float, float, float, float]) -> list[DatasetMetadata]:
        """Discover datasets matching the parameter and geographical bounds."""
        pass


    @abstractmethod
    def retrieve(self,
                 dataset:   DatasetMetadata,
                 bounds:    tuple[float, float, float, float]) -> xr.Dataset:
        """Retrieve the selected dataset within the geographical bounds."""
        pass