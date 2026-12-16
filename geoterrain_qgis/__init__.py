# SPDX-License-Identifier: GPL-2.0-or-later
def classFactory(iface):
    from .geoterrain import GeoTerrain
    return GeoTerrain(iface)
