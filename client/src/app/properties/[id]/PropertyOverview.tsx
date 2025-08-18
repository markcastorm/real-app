"use client";

import React from "react";
import { useGetPropertyQuery } from "@/state/api";
import { MapPin, Star, Home, Calendar, DollarSign } from "lucide-react";
import Loading from "@/components/Loading";

interface PropertyOverviewProps {
  propertyId: number;
}

const PropertyOverview: React.FC<PropertyOverviewProps> = ({ propertyId }) => {
  const { data: property, isLoading, error } = useGetPropertyQuery(propertyId);

  if (isLoading) return <Loading />;
  
  if (error || !property) {
    return (
      <div className="bg-white rounded-lg p-6 shadow-sm border border-gray-200">
        <p className="text-red-500">Property not found</p>
      </div>
    );
  }

  return (
    <div className="bg-white rounded-lg p-6 shadow-sm border border-gray-200">
      {/* Property Header */}
      <div className="mb-6">
        <div className="flex items-center text-sm text-gray-500 mb-2">
          <MapPin className="w-4 h-4 mr-1" />
          {property.location?.city}, {property.location?.state}
        </div>
        
        <h1 className="text-3xl font-bold text-gray-900 mb-3">{property.title}</h1>
        
        <div className="flex flex-wrap items-center gap-4 text-sm">
          <div className="flex items-center text-gray-600">
            <Home className="w-4 h-4 mr-1" />
            {property.property_type}
          </div>
          
          {property.availability_status && (
            <div className={`px-2 py-1 rounded-full text-xs font-medium ${
              property.availability_status === 'available' 
                ? 'bg-green-100 text-green-800'
                : property.availability_status === 'rented'
                ? 'bg-red-100 text-red-800'
                : 'bg-yellow-100 text-yellow-800'
            }`}>
              {property.availability_status.charAt(0).toUpperCase() + property.availability_status.slice(1)}
            </div>
          )}
          
          <div className="flex items-center text-yellow-500">
            <Star className="w-4 h-4 mr-1 fill-current" />
            <span className="text-gray-700">4.5 (23 Reviews)</span>
          </div>
        </div>
      </div>

      {/* Key Details Grid */}
      <div className="grid grid-cols-2 md:grid-cols-4 gap-4 p-4 bg-gray-50 rounded-lg mb-6">
        <div className="text-center">
          <div className="text-2xl font-bold text-gray-900">
            ${property.rent_amount?.toLocaleString()}
          </div>
          <div className="text-sm text-gray-500">Monthly Rent</div>
        </div>
        
        <div className="text-center">
          <div className="text-2xl font-bold text-gray-900">{property.bedrooms}</div>
          <div className="text-sm text-gray-500">Bedrooms</div>
        </div>
        
        <div className="text-center">
          <div className="text-2xl font-bold text-gray-900">{property.bathrooms}</div>
          <div className="text-sm text-gray-500">Bathrooms</div>
        </div>
        
        <div className="text-center">
          <div className="text-2xl font-bold text-gray-900">
            {property.square_feet?.toLocaleString()}
          </div>
          <div className="text-sm text-gray-500">Sq Ft</div>
        </div>
      </div>

      {/* Property Description */}
      <div>
        <h2 className="text-xl font-semibold text-gray-900 mb-4">About This Property</h2>
        <div className="prose prose-gray max-w-none">
          <p className="text-gray-600 leading-relaxed">
            {property.description || "No description available for this property."}
          </p>
        </div>
      </div>

      {/* Additional Details */}
      <div className="mt-6 pt-6 border-t border-gray-200">
        <h3 className="text-lg font-semibold text-gray-900 mb-4">Property Features</h3>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          <div className="flex items-center justify-between">
            <span className="text-gray-600">Furnished</span>
            <span className={`px-2 py-1 rounded text-xs font-medium ${
              property.furnished 
                ? 'bg-green-100 text-green-800' 
                : 'bg-gray-100 text-gray-800'
            }`}>
              {property.furnished ? 'Yes' : 'No'}
            </span>
          </div>
          
          <div className="flex items-center justify-between">
            <span className="text-gray-600">Parking Available</span>
            <span className={`px-2 py-1 rounded text-xs font-medium ${
              property.parking_available 
                ? 'bg-green-100 text-green-800' 
                : 'bg-gray-100 text-gray-800'
            }`}>
              {property.parking_available ? 'Yes' : 'No'}
            </span>
          </div>
          
          <div className="flex items-center justify-between">
            <span className="text-gray-600">Pets Allowed</span>
            <span className={`px-2 py-1 rounded text-xs font-medium ${
              property.pets_allowed 
                ? 'bg-green-100 text-green-800' 
                : 'bg-gray-100 text-gray-800'
            }`}>
              {property.pets_allowed ? 'Yes' : 'No'}
            </span>
          </div>
          
          <div className="flex items-center justify-between">
            <span className="text-gray-600">Smoking Allowed</span>
            <span className={`px-2 py-1 rounded text-xs font-medium ${
              property.smoking_allowed 
                ? 'bg-green-100 text-green-800' 
                : 'bg-gray-100 text-gray-800'
            }`}>
              {property.smoking_allowed ? 'Yes' : 'No'}
            </span>
          </div>
        </div>
      </div>

      {/* Lease Terms */}
      {(property.security_deposit || property.lease_term_months) && (
        <div className="mt-6 pt-6 border-t border-gray-200">
          <h3 className="text-lg font-semibold text-gray-900 mb-4">Lease Terms</h3>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            {property.security_deposit && (
              <div className="flex items-center justify-between">
                <span className="text-gray-600">Security Deposit</span>
                <span className="font-medium text-gray-900">
                  ${property.security_deposit.toLocaleString()}
                </span>
              </div>
            )}
            
            {property.lease_term_months && (
              <div className="flex items-center justify-between">
                <span className="text-gray-600">Lease Term</span>
                <span className="font-medium text-gray-900">
                  {property.lease_term_months} months
                </span>
              </div>
            )}
          </div>
        </div>
      )}
    </div>
  );
};

export default PropertyOverview;