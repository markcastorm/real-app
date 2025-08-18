"use client";

import React, { useEffect, useMemo } from "react";
import { MapContainer, TileLayer, Marker, Popup, useMap } from "react-leaflet";
import { LatLngBounds, LatLngExpression, DivIcon } from "leaflet";
import "leaflet/dist/leaflet.css";

interface Property {
  id: number;
  title: string;
  rent_amount: number;
  location?: {
    latitude?: number;
    longitude?: number;
    address?: string;
    city?: string;
    state?: string;
  };
}

interface MapProps {
  properties: Property[];
}

// Custom component to fit bounds when properties change
const MapController: React.FC<{ properties: Property[] }> = ({ properties }) => {
  const map = useMap();

  useEffect(() => {
    // Filter properties with valid coordinates
    const validProperties = properties.filter(
      property =>
        property.location?.latitude &&
        property.location?.longitude
    );

    if (validProperties.length === 0) return;

    if (validProperties.length === 1) {
      // Single property, center on it
      const property = validProperties[0];
      map.setView([property.location!.latitude!, property.location!.longitude!], 14);
    } else {
      // Multiple properties, fit bounds
      const bounds = new LatLngBounds(
        validProperties.map(property => [
          property.location!.latitude!,
          property.location!.longitude!
        ] as LatLngExpression)
      );
      map.fitBounds(bounds, { padding: [20, 20] });
    }
  }, [properties, map]);

  return null;
};

const Map: React.FC<MapProps> = ({ properties }) => {
  // Filter properties with valid coordinates
  const validProperties = useMemo(
    () => properties.filter(
      property =>
        property.location?.latitude &&
        property.location?.longitude
    ),
    [properties]
  );

  // Default center (NYC area)
  const defaultCenter: LatLngExpression = [40.7589, -73.9851];
  const defaultZoom = 10;

  // Create custom marker icon
  const createCustomIcon = (price: number) => {
    return new DivIcon({
      className: 'custom-div-icon',
      html: `
        <div style="
          width: 40px;
          height: 40px;
          background-color: #3b82f6;
          border: 3px solid white;
          border-radius: 50%;
          display: flex;
          align-items: center;
          justify-content: center;
          color: white;
          font-weight: bold;
          font-size: 12px;
          box-shadow: 0 2px 8px rgba(0,0,0,0.3);
          cursor: pointer;
          position: relative;
        ">
          $${Math.round(price / 1000)}k
        </div>
      `,
      iconSize: [40, 40],
      iconAnchor: [20, 20],
    });
  };

  // If no valid properties, show default view
  if (validProperties.length === 0) {
    return (
      <div className="h-full relative">
        <MapContainer
          center={defaultCenter}
          zoom={defaultZoom}
          className="w-full h-full"
          style={{ minHeight: "400px" }}
        >
          <TileLayer
            attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'
            url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
          />
        </MapContainer>
        
        <div className="absolute top-4 left-4 bg-white p-3 rounded-lg shadow-sm z-[1000]">
          <p className="text-gray-500 text-sm">No properties to display on map</p>
        </div>
      </div>
    );
  }

  return (
    <div className="h-full relative">
      <MapContainer
        center={defaultCenter}
        zoom={defaultZoom}
        className="w-full h-full"
        style={{ minHeight: "400px" }}
      >
        <TileLayer
          attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'
          url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
        />
        
        <MapController properties={validProperties} />
        
        {validProperties.map((property) => {
          const { latitude, longitude, address, city, state } = property.location!;
          
          return (
            <Marker
              key={property.id}
              position={[latitude!, longitude!]}
              icon={createCustomIcon(property.rent_amount)}
            >
              <Popup className="custom-popup">
                <div className="p-3 min-w-[200px]">
                  <h3 className="font-semibold text-lg mb-2 text-gray-900">
                    {property.title}
                  </h3>
                  <p className="text-blue-600 font-bold text-xl mb-2">
                    ${property.rent_amount?.toLocaleString()}/month
                  </p>
                  <p className="text-gray-600 text-sm mb-3">
                    {address || ''}, {city || ''}, {state || ''}
                  </p>
                  <button
                    onClick={() => window.location.href = `/properties/${property.id}`}
                    className="w-full bg-blue-600 text-white px-4 py-2 rounded-lg hover:bg-blue-700 transition-colors text-sm font-medium"
                  >
                    View Details
                  </button>
                </div>
              </Popup>
            </Marker>
          );
        })}
      </MapContainer>
      
      <div className="absolute bottom-4 right-4 bg-white p-2 rounded-lg shadow-sm z-[1000]">
        <p className="text-gray-600 text-xs">
          {validProperties.length} properties shown
        </p>
      </div>
    </div>
  );
};

export default Map;