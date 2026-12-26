"""
Copyright (c) 2026, James Parkes
All rights reserved.
Licensed under the BSD 3-Clause License.
See LICENSE.md for full license information.
"""


from dataclasses        import dataclass
from xml.etree          import ElementTree as ET

import numpy            as np
import requests     
import xarray           as xr
from osgeo              import gdal
from tqdm               import tqdm

from mepc.oplab.console import Console
from .base              import MEPCProviderAdapter, DatasetMetadata


EMODNET_WCS_URL     = "https://ows.emodnet-bathymetry.eu/wcs"
EMODNET_WCS_VERSION = "2.0.1"
WCS_NAMESPACES      = {"gml": "http://www.opengis.net/gml/3.2",
                       "wcs": "http://www.opengis.net/wcs/2.0"}


@dataclass
class EMODnetDatasetMetadata(DatasetMetadata):
    coverage_id : str = ""
    service_url : str = EMODNET_WCS_URL


class MEPCEMODnetAdapter(MEPCProviderAdapter):


    def __init__(self, preload_catalog: bool = False):
        super().__init__()

        self._cached_catalogue = None

        if preload_catalog:
            self._catalogue()


    def _catalogue(self):
        """Load and cache available EMODnet WCS coverages."""

        if self._cached_catalogue is None:
            self._cached_catalogue = gdal.Open(f"WCS:{EMODNET_WCS_URL}")

            if self._cached_catalogue is None:
                raise RuntimeError("Unable to open EMODnet WCS catalogue")

        return self._cached_catalogue


    def _coverage(self, coverage_id: str) -> tuple[float, float, float, float]:
        """Retrieve geographical bounds from WCS coverage metadata."""

        response = requests.get(EMODNET_WCS_URL,
                                params  = {"service"    : "WCS",
                                           "version"    : EMODNET_WCS_VERSION,
                                           "request"    : "DescribeCoverage",
                                           "coverageId" : coverage_id},
                                timeout = 30)

        response.raise_for_status()

        root = ET.fromstring(response.content)

        envelope = root.find(".//gml:Envelope", WCS_NAMESPACES)

        if envelope is None:
            raise ValueError(f"No geographical extent for {coverage_id}")

        if "4326" not in envelope.attrib.get("srsName", ""):
            raise ValueError(f"Unsupported coverage CRS: {coverage_id}")

        lower = envelope.find("gml:lowerCorner", WCS_NAMESPACES)
        upper = envelope.find("gml:upperCorner", WCS_NAMESPACES)

        if lower is None or upper is None:
            raise ValueError(f"Invalid geographical extent: {coverage_id}")

        minimum = [float(value) for value in lower.text.split()]
        maximum = [float(value) for value in upper.text.split()]

        axes = envelope.attrib.get("axisLabels", "").split()

        if axes == ["Lat", "Long"]:
            south, west = minimum
            north, east = maximum

        elif axes == ["Long", "Lat"]:
            west, south = minimum
            east, north = maximum

        else:
            raise ValueError(f"Unsupported coordinate axes: {axes}")

        return west, south, east, north


    def discover(self) -> list[str]:
        """Discover available EMODnet coverage identifiers."""

        catalogue = self._catalogue()

        variables = sorted({name.split("coverage=", 1)[1].split("&", 1)[0]
                            for name, description in catalogue.GetSubDatasets()
                            if "coverage=" in name})

        Console.info(f"Discovered {len(variables)} EMODnet coverages")

        return variables


    def search(self,
               parameter: str,
               bounds: tuple[float, float, float, float]) -> list[EMODnetDatasetMetadata]:
        """Find EMODnet coverages matching the parameter and area."""

        self._validate_bounds(bounds)

        available = self._coverage(parameter)

        if not self._intersects(bounds, available):
            return []

        results = [
            EMODnetDatasetMetadata(
                provider="emodnet",
                dataset_id=parameter,
                parameter=parameter,
                variables=[parameter],
                available_bounds=[available],
                coverage_id=parameter,
            )
        ]

        Console.info(f"Discovered {len(results)} matching EMODnet coverages")

        return results


    def retrieve(self,
                 dataset: EMODnetDatasetMetadata | list[EMODnetDatasetMetadata],
                 bounds: tuple[float, float, float, float],
                 verbose: bool = False) -> xr.Dataset | list[xr.Dataset]:
        """Retrieve one or more EMODnet coverages within the requested bounds."""

        self._validate_bounds(bounds)

        if isinstance(dataset, list):
            results = []

            with tqdm(dataset,
                      desc="Retrieving EMODnet datasets",
                      unit="dataset") as progress:

                for item in progress:
                    progress.set_description(f"Retrieving {item.dataset_id}")
                    results.append(self.retrieve(item, bounds, verbose))

            return results

        west, south, east, north = bounds

        if verbose:
            Console.info(f"Opening EMODnet coverage: {dataset.coverage_id}")

        response = requests.get(
            dataset.service_url,
            params=[
                ("service", "WCS"),
                ("version", EMODNET_WCS_VERSION),
                ("request", "GetCoverage"),
                ("coverageId", dataset.coverage_id),
                ("subset", f"Lat({south},{north})"),
                ("subset", f"Long({west},{east})"),
                ("format", "image/tiff"),
            ],
            timeout=180,
        )

        response.raise_for_status()

        response.raise_for_status()

        if not response.content.startswith((b"II*\x00", b"MM\x00*")):
            raise RuntimeError(
                f"EMODnet did not return a GeoTIFF: "
                f"{response.text[:500]}"
            )

        path = f"/vsimem/emodnet_{id(response)}.tif"

        gdal.FileFromMemBuffer(path, response.content)

        try:
            raster = gdal.Open(path)

            if raster is None:
                raise RuntimeError(
                    f"Unable to open coverage: {dataset.coverage_id}"
                )

            band = raster.GetRasterBand(1)
            values = band.ReadAsArray().astype(np.float32)

            nodata = band.GetNoDataValue()

            if nodata is not None:
                values[values == nodata] = np.nan

            transform = raster.GetGeoTransform()

            if transform[2] != 0 or transform[4] != 0:
                raise ValueError("Rotated raster grids are not supported")

            longitude = transform[0] + (
                np.arange(raster.RasterXSize) + 0.5
            ) * transform[1]

            latitude = transform[3] + (
                np.arange(raster.RasterYSize) + 0.5
            ) * transform[5]

            result = xr.Dataset(
                {
                    dataset.coverage_id: (
                        ("lat", "lon"),
                        values,
                    )
                },
                coords={
                    "lat": latitude,
                    "lon": longitude,
                },
            )

            result.attrs.update({
                "provider": dataset.provider,
                "dataset_id": dataset.dataset_id,
                "coverage_id": dataset.coverage_id,
                "parameter": dataset.parameter,
                "service_url": dataset.service_url,
                "crs": raster.GetProjection(),
            })

            result[dataset.coverage_id].attrs.update({
                "units": band.GetUnitType(),
                "description": band.GetDescription(),
            })

            raster = None

        finally:
            gdal.Unlink(path)

        if verbose:
            Console.info(f"Opened EMODnet coverage: {dataset.coverage_id}")

        return result