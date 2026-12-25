"""
Copyright (c) 2026, James Parkes
All rights reserved.
Licensed under the BSD 3-Clause License.
See LICENSE.md for full license information.
"""


from typing import Any


import copernicusmarine
import xarray as xr


from .base import MEPCProviderAdapter, DatasetMetadata
from mepc.include.console import Console



class MEPCCopernicusAdapter(MEPCProviderAdapter):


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
    def _variables(cls, metadata: Any) -> set[str]:
        """Extract variable identifiers from Copernicus catalogue metadata."""

        return {
            value
            for item in cls._walk(metadata)
            for key, value in item.items()
            if key in {"short_name", "variable_id"}
            and isinstance(value, str)
        }


    @classmethod
    def _coverage(cls, metadata: Any) -> list[tuple[float, float, float, float]]:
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

                name = str(
                    coordinate.get("coordinate_id")
                    or coordinate.get("axis")
                    or ""
                ).lower()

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
                west, east = axes["longitude"]

                extents.add((west, south, east, north))

        return sorted(extents)


    def discover(self,
                 parameter: str,
                 bounds: tuple[float, float, float, float]) -> list[DatasetMetadata]:
        """Discover Copernicus datasets matching the parameter and area."""

        self._validate_bounds(bounds)
        candidates = self._candidates(parameter, "copernicus")

        if not candidates:
            Console.warn(f"No Copernicus mapping for {parameter}")
            return []

        Console.info(f"Discovering Copernicus datasets for {parameter}")

        catalogue = copernicusmarine.describe(raise_on_error=True)
        products = catalogue.products or []
        total = sum(len(product.datasets or []) for product in products)

        parts = (
            (product, dataset, version, part)
            for product in products
            for dataset in product.datasets or []
            for version in dataset.versions or []
            for part in version.parts or []
        )

        results = []

        for product, dataset, version, part in parts:
            services = [service.model_dump() for service in part.services or []]

            matches = sorted(
                candidates & set().union(
                    *(self._variables(service) for service in services)
                )
            )

            extents = sorted({
                extent
                for service in services
                for extent in self._coverage(service)
            })

            if not matches or not any(
                self._intersects(bounds, extent) for extent in extents
            ):
                continue

            results.append(
                DatasetMetadata(
                    provider="copernicus",
                    product_id=product.product_id,
                    dataset_id=dataset.dataset_id,
                    parameter=parameter,
                    variables=matches,
                    available_bounds=extents,
                    dataset_version=version.label,
                    dataset_part=part.name,
                )
            )

        Console.info(
            f"Discovered {len(results)} matches from {total} Copernicus datasets"
        )

        return results


    def retrieve(self,
                 dataset: DatasetMetadata,
                 bounds: tuple[float, float, float, float]) -> xr.Dataset:
        """Open a Copernicus dataset within the requested bounds."""

        self._validate_bounds(bounds)

        west, south, east, north = bounds

        Console.info(f"Opening Copernicus dataset: {dataset.dataset_id}")

        result = copernicusmarine.open_dataset(
            dataset_id=dataset.dataset_id,
            dataset_version=dataset.dataset_version,
            dataset_part=dataset.dataset_part,
            variables=dataset.variables,
            minimum_longitude=west,
            maximum_longitude=east,
            minimum_latitude=south,
            maximum_latitude=north,
        )

        result.attrs.update({
            "provider": dataset.provider,
            "product_id": dataset.product_id,
            "dataset_id": dataset.dataset_id,
            "dataset_version": dataset.dataset_version,
            "dataset_part": dataset.dataset_part,
            "parameter": dataset.parameter,
        })

        Console.info(f"Opened Copernicus dataset: {dataset.dataset_id}")

        return result