"""
Copyright (c) 2026, James Parkes
All rights reserved.
Licensed under the BSD 3-Clause License.
See LICENSE.md for full license information.
"""


from dataclasses import dataclass

import xarray as xr
from tqdm import tqdm

from mepc.oplab.console import Console
from .base import MEPCProviderAdapter, DatasetMetadata


GEBCO_VERSION     = "2026"
GEBCO_OPENDAP_URL = ("https://dap.ceda.ac.uk/thredds/dodsC/"
                     "bodc/gebco/global/gebco_2026/"
                     "ice_surface_elevation/netcdf/GEBCO_2026.nc")
GEBCO_BOUNDS      = (-180.0, -90.0, 180.0, 90.0)


@dataclass
class GEBCODatasetMetadata(DatasetMetadata):
    grid_version: str = GEBCO_VERSION
    url:          str = GEBCO_OPENDAP_URL



class MEPCGEBCOAdapter(MEPCProviderAdapter):


    def discover(self) -> list[str]:
        """Discover available GEBCO variable identifiers."""

        with xr.open_dataset(GEBCO_OPENDAP_URL, engine="netcdf4") as source:
            variables = sorted(source.data_vars)

        Console.info(f"Discovered {len(variables)} GEBCO variables")

        return variables


    def search(self,
               parameter: str,
               bounds: tuple[float, float, float, float]) -> list[GEBCODatasetMetadata]:
        """Find GEBCO datasets matching the parameter and geographical bounds."""

        self._validate_bounds(bounds)

        if not self._intersects(bounds, GEBCO_BOUNDS):
            return []

        with xr.open_dataset(GEBCO_OPENDAP_URL, engine="netcdf4") as source:
            if parameter not in source.data_vars:
                return []

        results = [GEBCODatasetMetadata(provider = "gebco",
                                dataset_id = f"GEBCO_{GEBCO_VERSION}",
                                parameter = parameter,
                                variables = [parameter],
                                available_bounds = [GEBCO_BOUNDS])]

        Console.info(f"Discovered {len(results)} GEBCO datasets")

        return results


    def retrieve(self,
                 dataset : GEBCODatasetMetadata | list[GEBCODatasetMetadata],
                 bounds  : tuple[float, float, float, float],
                 verbose : bool = False) -> xr.Dataset | list[xr.Dataset]:
        """Open one or more GEBCO datasets within the requested bounds."""

        self._validate_bounds(bounds)

        if isinstance(dataset, list):
            results = []

            with tqdm(dataset,
                      desc="Retrieving GEBCO datasets",
                      unit="dataset") as progress:

                for item in progress:
                    progress.set_description(f"Retrieving {item.dataset_id}")
                    results.append(self.retrieve(item, bounds, verbose))

            return results

        west, south, east, north = bounds

        if verbose:
            Console.info(f"Opening GEBCO dataset: {dataset.dataset_id}")

        with xr.open_dataset(dataset.url, engine="netcdf4") as source:
            result = source[dataset.variables].sel(lon = slice(west, east),
                                                   lat = slice(south, north)).load()

        result.attrs.update({"provider": dataset.provider,
                             "dataset_id": dataset.dataset_id,
                             "grid_version": dataset.grid_version,
                             "parameter": dataset.parameter,
                             "source_url": dataset.url,
                             "doi": "10.5285/4f68d5c7-45eb-f999-e063-7086abc036fa"})

        if verbose:
            Console.info(f"Opened GEBCO dataset: {dataset.dataset_id}")

        return result