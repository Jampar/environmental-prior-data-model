"""
Copyright (c) 2026, James Parkes
All rights reserved.
Licensed under the BSD 3-Clause License.
See LICENSE.md for full license information.
"""


import json
import os
from abc                  import ABC, abstractmethod
from dataclasses          import dataclass
from pathlib              import Path

import xarray as xr
from dotenv               import load_dotenv
from osgeo                import ogr

from mepc.oplab.console   import Console


MIN_LONGITUDE, MAX_LONGITUDE = -180.0, 180.0
MIN_LATITUDE,  MAX_LATITUDE  = -90.0, 90.0


@dataclass
class DatasetMetadata:
    provider:         str
    dataset_id:       str
    parameter:        str
    variables:        list[str]
    available_bounds: list[tuple[float, float, float, float]]


class MEPCProviderAdapter(ABC):


    def __init__(self):
        pass

    @staticmethod
    def _validate_bounds(bounds: tuple[float, float, float, float]) -> None:
        """Validate WGS84 bounds ordered west, south, east, north."""

        west, south, east, north = bounds

        if not (MIN_LONGITUDE <= west < east <= MAX_LONGITUDE):
            Console.quit("Invalid longitude bounds")

        if not (MIN_LATITUDE <= south < north <= MAX_LATITUDE):
            Console.quit("Invalid latitude bounds")


    @classmethod
    def _intersects(cls,
                    requested: tuple[float, float, float, float],
                    available: tuple[float, float, float, float]) -> bool:
        """Check whether two WGS84 bounding boxes intersect."""

        cls._validate_bounds(requested)
        cls._validate_bounds(available)

        west1, south1, east1, north1 = requested
        west2, south2, east2, north2 = available

        return (west1 <= east2 and east1 >= west2 and
                south1 <= north2 and north1 >= south2)

   
    @abstractmethod
    def discover(self) -> list[DatasetMetadata]:
        """Discover datasets and parameters available from the provider."""
        pass


    @abstractmethod
    def search(self,
               parameter: str,
               bounds: tuple[float, float, float, float]) -> list[DatasetMetadata]:
        """Find datasets matching a parameter and geographical bounds."""
        pass


    @abstractmethod
    def retrieve(self,
                 dataset: DatasetMetadata,
                 bounds: tuple[float, float, float, float]) -> xr.Dataset:
        """Retrieve a selected dataset within the geographical bounds."""
        pass