"""
Copyright (c) 2026, James Parkes
All rights reserved.
Licensed under the BSD 3-Clause License.
See LICENSE.md for full license information.
"""


import logging
from dataclasses import dataclass
from typing import Any

import copernicusmarine
import xarray as xr
from tqdm import tqdm

from mepc.oplab.console import Console
from .base import MEPCProviderAdapter, DatasetMetadata


@dataclass
class CopernicusDatasetMetadata(DatasetMetadata):
    product_id:      str | None = None
    dataset_version: str | None = None
    dataset_part:    str | None = None


class MEPCCopernicusAdapter(MEPCProviderAdapter):


    def __init__(self, preload_catalog: bool = False):
        super().__init__()

        self._cached_catalogue = None

        logging.getLogger("copernicusmarine").setLevel(logging.WARNING)

        if preload_catalog:
            self._catalogue()


    @staticmethod
    def _walk(metadata: Any):
        """Iterate through nested catalogue metadata."""

        if isinstance(metadata, dict):
            yield metadata

            for value in metadata.values():
                yield from MEPCCopernicusAdapter._walk(value)

        elif isinstance(metadata, list):
            for value in metadata:
                yield from MEPCCopernicusAdapter._walk(value)


    @classmethod
    def _variables(cls, 
                   metadata: Any) -> set[str]:
        """Extract variable identifiers from Copernicus catalogue metadata."""

        return {value for item       in cls._walk(metadata)
                      for key, value in item.items()
                if key in {"short_name", "variable_id"} and isinstance(value, str)}


    @classmethod
    def _coverage(cls, 
                  metadata: Any) -> list[tuple[float, float, float, float]]:
        """Extract geographical extents from Copernicus catalogue metadata."""

        extents = set()

        for item in cls._walk(metadata):
            coordinates = item.get("coordinates")

            if not isinstance(coordinates, list):
                continue

            axes = {}

            for coordinate in coordinates:
                if not isinstance(coordinate, dict):
                    continue

                name = str(coordinate.get("coordinate_id")  or 
                           coordinate.get("axis")           or "").lower()

                minimum = coordinate.get("minimum_value")
                maximum = coordinate.get("maximum_value")

                if minimum is None or maximum is None:
                    continue

                if name in {"latitude", "lat"}:
                    axes["latitude"] = (float(minimum), float(maximum))

                elif name in {"longitude", "lon"}:
                    axes["longitude"] = (float(minimum), float(maximum))

            if "latitude" in axes and "longitude" in axes:
                south, north = axes["latitude"]
                west,  east  = axes["longitude"]

                extents.add((west, south, east, north))

        return sorted(extents)


    def _catalogue(self):
        """Load and cache the Copernicus catalogue."""

        if self._cached_catalogue is None:
            self._cached_catalogue = copernicusmarine.describe(raise_on_error = True)

        return self._cached_catalogue


    def discover(self) -> list[str]:
        """Discover available variable identifiers from the Copernicus catalogue."""

        metadata = self._catalogue().model_dump()
        variables = sorted(self._variables(metadata))

        Console.info(f"Discovered {len(variables)} Copernicus variables")

        return variables

    
    def search(self,
               parameter: str | list[str],
               bounds: tuple[float, float, float, float]) -> list[CopernicusDatasetMetadata]:
        """Find Copernicus datasets matching the parameters and geographical bounds."""


        self._validate_bounds(bounds)

        candidates = {parameter} if isinstance(parameter, str) else set(parameter)

        if not candidates:
            return []

        Console.info(f"Searching Copernicus datasets for {', '.join(sorted(candidates))}")


        catalogue = self._catalogue()
        products = catalogue.products or []
        total = sum(len(product.datasets or []) for product in products)


        parts = ((product, dataset, version, part)
                     for product in products
                     for dataset in product.datasets or []
                     for version in dataset.versions or []
                     for part in version.parts or [])


        results = []


        for product, dataset, version, part in parts:

            services = [
                metadata
                for service in part.services or []
                if (metadata := service.model_dump())
                and (metadata.get("service_format") or "").lower() != "sqlite"
            ]

            if not services:
                continue

            matches = sorted(
                candidates & set().union(
                    *(self._variables(service) for service in services)
                )
            )

            if not matches:
                continue

            extents = sorted({
                extent
                for service in services
                for extent in self._coverage(service)
            })

            if not any(self._intersects(bounds, extent) for extent in extents):
                continue

            results.append(
                CopernicusDatasetMetadata(
                    provider="copernicus",
                    product_id=product.product_id,
                    dataset_id=dataset.dataset_id,
                    parameter=", ".join(sorted(candidates)),
                    variables=matches,
                    available_bounds=extents,
                    dataset_version=version.label,
                    dataset_part=part.name,
                )
            )

        Console.info(f"Discovered {len(results)} matches from {total} Copernicus datasets")

        return results


    def retrieve(self,
                 dataset : CopernicusDatasetMetadata | list[CopernicusDatasetMetadata],
                 bounds  : tuple[float, float, float, float],
                 verbose : bool = False) -> xr.Dataset | list[xr.Dataset]:
        """Open one or more Copernicus datasets within the requested bounds."""

        self._validate_bounds(bounds)
        
        if isinstance(dataset, list):
            results = []

            with tqdm(dataset, 
                      desc  = "Retrieving Copernicus datasets", 
                      unit  = "dataset") as progress:
                
                for item in progress:
                    progress.set_description(f"Retrieving {item.dataset_id}")
                    results.append(self.retrieve(item, bounds, verbose))

            return results

        west, south, east, north = bounds

        if verbose: 
            Console.info(f"Opening Copernicus dataset: {dataset.dataset_id}")

        result = copernicusmarine.open_dataset(dataset_id        = dataset.dataset_id,
                                               dataset_version   = dataset.dataset_version,
                                               dataset_part      = dataset.dataset_part,
                                               variables         = dataset.variables,
                                               minimum_longitude = west,
                                               maximum_longitude = east,
                                               minimum_latitude  = south,
                                               maximum_latitude  = north)

        result.attrs.update({"provider":        dataset.provider,
                             "product_id":      dataset.product_id,
                             "dataset_id":      dataset.dataset_id,
                             "dataset_version": dataset.dataset_version,
                             "dataset_part":    dataset.dataset_part,
                             "parameter":       dataset.parameter})

        if verbose: 
            Console.info(f"Opened Copernicus dataset: {dataset.dataset_id}")

        return result