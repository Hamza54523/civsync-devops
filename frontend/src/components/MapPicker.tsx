// Map for choosing the problem location (FR-08). Leaflet + OpenStreetMap tiles.
// The citizen clicks the map (or uses "My location") to place the pin.
import 'leaflet/dist/leaflet.css'
import { CircleMarker, MapContainer, Rectangle, TileLayer, useMap, useMapEvents } from 'react-leaflet'
import type { LatLngBoundsExpression } from 'leaflet'
import { useEffect } from 'react'
import { SERVICE_BOUNDS } from '../utils/geo'
import type { Point } from '../utils/geo'

const BOX: LatLngBoundsExpression = [[SERVICE_BOUNDS.south, SERVICE_BOUNDS.west], [SERVICE_BOUNDS.north, SERVICE_BOUNDS.east]]
const CENTRE: [number, number] = [33.6, 73.05]


function ClickToPlace({ onPick }: { onPick: (p: Point) => void }) {
  useMapEvents({ click: (e) => onPick({ lat: e.latlng.lat, lng: e.latlng.lng }) })
  return null
}

function FollowPoint({ value }: { value: Point | null }) {
  const map = useMap()
  useEffect(() => { if (value) map.panTo([value.lat, value.lng]) }, [map, value])
  return null
}

export function MapPicker({ value, onChange, readOnly = false, height = 320 }:
  { value: Point | null; onChange?: (p: Point) => void; readOnly?: boolean; height?: number }) {
  return (
    <div className="overflow-hidden rounded-md border border-slate-300" style={{ height }} data-testid="map">
      <MapContainer center={value ? [value.lat, value.lng] : CENTRE} zoom={value ? 15 : 12} style={{ height: '100%' }}
                    scrollWheelZoom={!readOnly}>
        <TileLayer attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'
                   url="https://tile.openstreetmap.org/{z}/{x}/{y}.png" />
        <Rectangle bounds={BOX} pathOptions={{ color: '#1d4ed8', weight: 1, fillOpacity: 0.03 }} interactive={false} />
        {value && <CircleMarker center={[value.lat, value.lng]} radius={9} pathOptions={{ color: '#b91c1c', fillOpacity: 0.8 }} />}
        {!readOnly && onChange && <ClickToPlace onPick={onChange} />}
        <FollowPoint value={value} />
      </MapContainer>
    </div>
  )
}
