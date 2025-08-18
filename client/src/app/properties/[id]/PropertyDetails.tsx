"use client";

import React from "react";
import { useGetPropertyQuery } from "@/state/api";
import { 
  Home, 
  Calendar, 
  Ruler, 
  Car, 
  PawPrint, 
  Cigarette,
  Sofa,
  Shield,
  Clock
} from "lucide-react";
import Loading from "@/components/Loading";

interface PropertyDetailsProps {
  propertyId: number;
}

const PropertyDetails: React.FC<PropertyDetailsProps> = ({ propertyId }) => {
  const { data: property, isLoading, error } = useGetPropertyQuery(propertyId);

  if (isLoading) return <Loading />;
  
  if (error || !property) {
    return (
      <div className="bg-white rounded-lg p-6 shadow-sm border border-gray-200">
        <p className="text-red-500">Unable to load property details</p>
      </div>
    );
  }

  // Parse amenities if they exist and are stored as JSON string
  let amenities: string[] = [];
  if (property.amenities) {
    try {
      amenities = typeof property.amenities === 'string' 
        ? JSON.parse(property.amenities) 
        : property.amenities;
    } catch {
      amenities = Array.isArray(property.amenities) ? property.amenities : [];
    }
  }

  const propertySpecs = [
    {
      icon: Home,
      label: "Property Type",
      value: property.property_type || "Not specified"
    },
    {
      icon: Ruler,
      label: "Square Footage",
      value: property.square_feet ? `${property.square_feet.toLocaleString()} sq ft` : "Not specified"
    },
    {
      icon: Calendar,
      label: "Available From",
      value: property.available_date 
        ? new Date(property.available_date).toLocaleDateString()
        : "Available now"
    },
    {
      icon: Clock,
      label: "Lease Term",
      value: property.lease_term_months ? `${property.lease_term_months} months` : "Flexible"
    }
  ];

  const features = [
    {
      icon: Sofa,
      label: "Furnished",
      available: property.furnished,
      description: property.furnished ? "Fully furnished" : "Unfurnished"
    },
    {
      icon: Car,
      label: "Parking",
      available: property.parking_available,
      description: property.parking_available ? "Parking included" : "No parking"
    },
    {
      icon: PawPrint,
      label: "Pets",
      available: property.pets_allowed,
      description: property.pets_allowed ? "Pets welcome" : "No pets allowed"
    },
    {
      icon: Cigarette,
      label: "Smoking",
      available: property.smoking_allowed,
      description: property.smoking_allowed ? "Smoking allowed" : "Non-smoking"
    }
  ];

  return (
    <div className="space-y-6">
      {/* Property Specifications */}
      <div className="bg-white rounded-lg p-6 shadow-sm border border-gray-200">
        <h2 className="text-xl font-semibold text-gray-900 mb-6">Property Specifications</h2>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          {propertySpecs.map((spec, index) => (
            <div key={index} className="flex items-center space-x-3">
              <div className="p-2 bg-primary/10 rounded-lg">
                <spec.icon className="h-5 w-5 text-primary" />
              </div>
              <div>
                <div className="text-sm text-gray-500">{spec.label}</div>
                <div className="font-medium text-gray-900">{spec.value}</div>
              </div>
            </div>
          ))}
        </div>
      </div>

      {/* Features & Amenities */}
      <div className="bg-white rounded-lg p-6 shadow-sm border border-gray-200">
        <h2 className="text-xl font-semibold text-gray-900 mb-6">Features & Amenities</h2>
        
        {/* Property Features */}
        <div className="mb-6">
          <h3 className="text-lg font-medium text-gray-800 mb-4">Property Features</h3>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            {features.map((feature, index) => (
              <div key={index} className="flex items-center space-x-3">
                <div className={`p-2 rounded-lg ${
                  feature.available 
                    ? 'bg-green-100 text-green-600' 
                    : 'bg-gray-100 text-gray-400'
                }`}>
                  <feature.icon className="h-5 w-5" />
                </div>
                <div>
                  <div className="font-medium text-gray-900">{feature.label}</div>
                  <div className="text-sm text-gray-500">{feature.description}</div>
                </div>
              </div>
            ))}
          </div>
        </div>

        {/* Amenities */}
        {amenities.length > 0 && (
          <div>
            <h3 className="text-lg font-medium text-gray-800 mb-4">Building Amenities</h3>
            <div className="grid grid-cols-2 md:grid-cols-3 gap-3">
              {amenities.map((amenity, index) => (
                <div 
                  key={index} 
                  className="flex items-center space-x-2 p-3 bg-gray-50 rounded-lg"
                >
                  <div className="w-2 h-2 bg-primary rounded-full"></div>
                  <span className="text-sm text-gray-700 capitalize">
                    {amenity.replace(/([A-Z])/g, ' $1').trim()}
                  </span>
                </div>
              ))}
            </div>
          </div>
        )}

        {amenities.length === 0 && (
          <div>
            <h3 className="text-lg font-medium text-gray-800 mb-4">Building Amenities</h3>
            <p className="text-gray-500 text-sm">No specific amenities listed for this property.</p>
          </div>
        )}
      </div>

      {/* Financial Details */}
      <div className="bg-white rounded-lg p-6 shadow-sm border border-gray-200">
        <h2 className="text-xl font-semibold text-gray-900 mb-6">Financial Details</h2>
        <div className="space-y-4">
          <div className="flex justify-between items-center py-3 border-b border-gray-100">
            <span className="text-gray-600">Monthly Rent</span>
            <span className="text-lg font-semibold text-gray-900">
              ${property.rent_amount?.toLocaleString()}
            </span>
          </div>
          
          {property.security_deposit && (
            <div className="flex justify-between items-center py-3 border-b border-gray-100">
              <span className="text-gray-600">Security Deposit</span>
              <span className="font-medium text-gray-900">
                ${property.security_deposit.toLocaleString()}
              </span>
            </div>
          )}
          
          <div className="flex justify-between items-center py-3">
            <span className="text-gray-600">Total Move-in Cost</span>
            <span className="text-lg font-semibold text-primary">
              ${((property.rent_amount || 0) + (property.security_deposit || 0)).toLocaleString()}
            </span>
          </div>
        </div>
      </div>
    </div>
  );
};

export default PropertyDetails;