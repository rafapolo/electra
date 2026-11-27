#!/usr/bin/env python3
"""Fundo do mapa: contorno das UFs (geobr), simplificado no beelink. Saída: uf.json (GeoJSON)."""
import json
from pathlib import Path

from lake import consulta, pq

S = Path(__file__).parent
rows = consulta(f"""SELECT sigla_uf uf,
  ST_AsGeoJSON(ST_SimplifyPreserveTopology(geometria, 0.02)) gj FROM {pq('br_geobr_mapas/uf')}""")


def arred(c):
    return [arred(x) for x in c] if isinstance(c[0], list) else [round(c[0], 3), round(c[1], 3)]


fc = {"type": "FeatureCollection", "features": [
    {"type": "Feature", "properties": {"uf": r["uf"]},
     "geometry": {**(g := r["gj"] if isinstance(r["gj"], dict) else json.loads(r["gj"])), "coordinates": arred(g["coordinates"])}} for r in rows]}
(S / "uf.json").write_text(json.dumps(fc, separators=(",", ":")))
print(f"{len(rows)} UFs -> uf.json, {(S / 'uf.json').stat().st_size / 1e3:.0f} KB")
