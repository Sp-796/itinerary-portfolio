# Itinerario Madrid y Roma (14 Dias)

Proyecto de portafolio en Python + HTML/CSS + Leaflet para validar y visualizar un itinerario diario con rutas reales (OSRM + fallback).

## Estructura
- `build_itinerary.py`: genera `data/itinerary.csv` con coordenadas, fechas ISO y modos (`walking`/`transit`).
- `validate_itinerary.py`: audita esquema, tipos, rangos geograficos y orden cronologico.
- `dist/index.html`: vista interactiva por dia con mapa OpenStreetMap, ruta OSRM y enlaces a Google Maps / `geo:`.

## Uso
```bash
python build_itinerary.py
python validate_itinerary.py --path data/itinerary.csv
```
