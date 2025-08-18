"use client";

import React from "react";
import { MapContainer, TileLayer, Marker, Popup } from "react-leaflet";
import { LatLngExpression, DivIcon } from "leaflet";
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

interface SinglePropertyMapProps {
  property: Property;
}

const SinglePropertyMap: React.FC<SinglePropertyMapProps> = ({ property }) => {
  if (!property.location?.latitude || !property.location?.longitude) {
    return (
      <div className="h-full flex items-center justify-center bg-gray-100">
        <p className="text-gray-500">Location not available</p>
      </div>
    );
  }

  const position: LatLngExpression = [
    property.location.latitude,
    property.location.longitude
  ];

  // Create custom marker icon
  const createPropertyIcon = () => {
    return new DivIcon({
      className: 'custom-div-icon',
      html: `
        <div style="
          width: 40px;
          height: 40px;
          background-color: #dc2626;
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
          🏠
        </div>
      `,
      iconSize: [40, 40],
      iconAnchor: [20, 20],
    });
  };

  return (
    <MapContainer
      center={position}
      zoom={15}
      className="w-full h-full"
      style={{ minHeight: "256px" }}
    >
      <TileLayer
        attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'
        url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
      />
      
      <Marker
        position={position}
        icon={createPropertyIcon()}
      >
        <Popup className="custom-popup">
          <div className="p-3 min-w-[200px]">
            <h3 className="font-semibold text-lg mb-2 text-gray-900">
              {property.title}
            </h3>
            <p className="text-blue-600 font-bold text-xl mb-2">
              ${property.rent_amount?.toLocaleString()}/month
            </p>
            <p className="text-gray-600 text-sm">
              {property.location.address}, {property.location.city}, {property.location.state}
            </p>
          </div>
        </Popup>
      </Marker>
    </MapContainer>
  );
};

export default SinglePropertyMap;