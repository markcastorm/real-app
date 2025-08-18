"use client";

import React from "react";
import { useGetPropertyQuery } from "@/state/api";
import { MapPin, Navigation } from "lucide-react";
import dynamic from "next/dynamic";
import Loading from "@/components/Loading";

// Dynamically import the Map component to avoid SSR issues with Leaflet
const SinglePropertyMap = dynamic(() => import("./SinglePropertyMap"), {
  ssr: false,
  loading: () => (
    <div className="h-64 bg-gray-100 rounded-lg flex items-center justify-center">
      <Loading />
    </div>
  ),
});

interface PropertyLocationProps {
  propertyId: number;
}

const PropertyLocation: React.FC<PropertyLocationProps> = ({ propertyId }) => {
  const { data: property, isLoading, error } = useGetPropertyQuery(propertyId);

  if (isLoading) return <Loading />;
  
  if (error || !property) {
    return (
      <div className="bg-white rounded-lg p-6 shadow-sm border border-gray-200">
        <p className="text-red-500">Unable to load property location</p>
      </div>
    );
  }

  const hasLocation = property.location?.latitude && property.location?.longitude;

  return (
    <div className="bg-white rounded-lg p-6 shadow-sm border border-gray-200">
      <h2 className="text-xl font-semibold text-gray-900 mb-6">Location</h2>
      
      {/* Address Information */}
      <div className="mb-6">
        <div className="flex items-start space-x-3">
          <MapPin className="h-5 w-5 text-primary mt-1" />
          <div>
            <div className="font-medium text-gray-900">
              {property.location?.address || "Address not available"}
            </div>
            <div className="text-gray-600">
              {property.location?.city}, {property.location?.state} {property.location?.zip_code}
            </div>
            {property.location?.country && (
              <div className="text-gray-500 text-sm">
                {property.location.country}
              </div>
            )}
          </div>
        </div>
      </div>

      {/* Map */}
      {hasLocation ? (
        <div className="mb-6">
          <div className="h-64 rounded-lg overflow-hidden border border-gray-200">
            <SinglePropertyMap property={property} />
          </div>
        </div>
      ) : (
        <div className="mb-6">
          <div className="h-64 bg-gray-100 rounded-lg flex items-center justify-center border border-gray-200">
            <div className="text-center">
              <MapPin className="h-8 w-8 text-gray-400 mx-auto mb-2" />
              <p className="text-gray-500">Location not available on map</p>
            </div>
          </div>
        </div>
      )}

      {/* Neighborhood Information */}
      {property.location?.neighborhood && (
        <div className="mb-6">
          <h3 className="text-lg font-medium text-gray-800 mb-3">Neighborhood</h3>
          <div className="bg-gray-50 rounded-lg p-4">
            <p className="text-gray-700">{property.location.neighborhood}</p>
          </div>
        </div>
      )}

      {/* Directions Button */}
      {hasLocation && (
        <div className="flex gap-3">
          <button
            onClick={() => {
              const url = `https://www.google.com/maps/dir/?api=1&destination=${property.location?.latitude},${property.location?.longitude}`;
              window.open(url, '_blank');
            }}
            className="flex items-center space-x-2 px-4 py-2 bg-primary text-white rounded-lg hover:bg-primary/90 transition-colors"
          >
            <Navigation className="h-4 w-4" />
            <span>Get Directions</span>
          </button>
          
          <button
            onClick={() => {
              const url = `https://www.google.com/maps/search/?api=1&query=${property.location?.latitude},${property.location?.longitude}`;
              window.open(url, '_blank');
            }}
            className="flex items-center space-x-2 px-4 py-2 border border-gray-300 text-gray-700 rounded-lg hover:bg-gray-50 transition-colors"
          >
            <MapPin className="h-4 w-4" />
            <span>View on Google Maps</span>
          </button>
        </div>
      )}

      {/* Location Details */}
      <div className="mt-6 pt-6 border-t border-gray-200">
        <h3 className="text-lg font-medium text-gray-800 mb-4">Area Information</h3>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4 text-sm">
          <div>
            <span className="text-gray-500">Coordinates:</span>
            <span className="ml-2 text-gray-700">
              {hasLocation 
                ? `${property.location?.latitude?.toFixed(6)}, ${property.location?.longitude?.toFixed(6)}`
                : "Not available"
              }
            </span>
          </div>
          
          {property.location?.zip_code && (
            <div>
              <span className="text-gray-500">ZIP Code:</span>
              <span className="ml-2 text-gray-700">{property.location.zip_code}</span>
            </div>
          )}
        </div>
      </div>
    </div>
  );
};

export default PropertyLocation;