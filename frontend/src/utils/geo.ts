// Must match REPORT_MAP_BOUNDS in backend/config/settings.py (the server checks it again).
export const SERVICE_BOUNDS = { south: 33.45, north: 33.75, west: 72.9, east: 73.25 }

export type Point = { lat: number; lng: number }

export function insideServiceArea(p: Point) {
  return p.lat >= SERVICE_BOUNDS.south && p.lat <= SERVICE_BOUNDS.north && p.lng >= SERVICE_BOUNDS.west && p.lng <= SERVICE_BOUNDS.east
}
