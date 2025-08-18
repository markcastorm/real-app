"use client";

import React from "react";
import { useGetPropertyQuery } from "@/state/api";
import { useAuth } from "@/app/(auth)/authProvider";
import { Phone, Mail, MessageCircle, Heart, Calendar } from "lucide-react";
import { Button } from "@/components/ui/button";
import Loading from "@/components/Loading";

interface ContactWidgetProps {
  propertyId: number;
  onOpenApplication: () => void;
}

const ContactWidget: React.FC<ContactWidgetProps> = ({ 
  propertyId, 
  onOpenApplication 
}) => {
  const { data: property, isLoading, error } = useGetPropertyQuery(propertyId);
  const { user, isAuthenticated } = useAuth();

  if (isLoading) return <Loading />;
  
  if (error || !property) {
    return (
      <div className="bg-white rounded-lg p-6 shadow-sm border border-gray-200">
        <p className="text-red-500">Unable to load contact information</p>
      </div>
    );
  }

  const handleContact = (method: 'phone' | 'email') => {
    if (method === 'phone' && property.manager?.phone_number) {
      window.location.href = `tel:${property.manager.phone_number}`;
    } else if (method === 'email' && property.manager?.email) {
      window.location.href = `mailto:${property.manager.email}?subject=Inquiry about ${property.title}`;
    }
  };

  const handleScheduleViewing = () => {
    // This would open a scheduling modal or redirect to a scheduling page
    alert("Schedule viewing functionality would be implemented here");
  };

  const handleAddToFavorites = () => {
    // This would add the property to favorites
    alert("Add to favorites functionality would be implemented here");
  };

  return (
    <div className="space-y-4">
      {/* Price Card */}
      <div className="bg-white rounded-lg p-6 shadow-sm border border-gray-200">
        <div className="text-center mb-6">
          <div className="text-3xl font-bold text-gray-900">
            ${property.rent_amount?.toLocaleString()}
          </div>
          <div className="text-gray-500">per month</div>
        </div>

        {/* Action Buttons */}
        <div className="space-y-3">
          {isAuthenticated && user?.userRole === 'tenant' && (
            <Button 
              onClick={onOpenApplication}
              className="w-full bg-primary hover:bg-primary/90 text-white"
              size="lg"
            >
              Apply Now
            </Button>
          )}
          
          <Button 
            onClick={handleScheduleViewing}
            variant="outline"
            className="w-full"
            size="lg"
          >
            <Calendar className="w-4 h-4 mr-2" />
            Schedule Viewing
          </Button>
          
          <Button 
            onClick={handleAddToFavorites}
            variant="outline"
            className="w-full"
            size="lg"
          >
            <Heart className="w-4 h-4 mr-2" />
            Save to Favorites
          </Button>
        </div>

        {!isAuthenticated && (
          <div className="mt-4 p-3 bg-gray-50 rounded-lg text-center">
            <p className="text-sm text-gray-600">
              <a href="/signin" className="text-primary hover:underline">
                Sign in
              </a>{" "}
              to apply for this property
            </p>
          </div>
        )}
      </div>

      {/* Contact Information */}
      <div className="bg-white rounded-lg p-6 shadow-sm border border-gray-200">
        <h3 className="text-lg font-semibold text-gray-900 mb-4">Contact Property Manager</h3>
        
        {property.manager ? (
          <div className="space-y-4">
            <div className="flex items-center space-x-3">
              <div className="w-12 h-12 bg-primary rounded-full flex items-center justify-center">
                <span className="text-white font-semibold">
                  {property.manager.name?.charAt(0).toUpperCase() || 'M'}
                </span>
              </div>
              <div>
                <div className="font-medium text-gray-900">
                  {property.manager.name || 'Property Manager'}
                </div>
                <div className="text-sm text-gray-500">Property Manager</div>
              </div>
            </div>

            <div className="space-y-2">
              {property.manager.phone_number && (
                <button
                  onClick={() => handleContact('phone')}
                  className="flex items-center space-x-3 w-full p-3 rounded-lg border border-gray-200 hover:bg-gray-50 transition-colors"
                >
                  <Phone className="w-4 h-4 text-primary" />
                  <span className="text-gray-900">{property.manager.phone_number}</span>
                </button>
              )}
              
              {property.manager.email && (
                <button
                  onClick={() => handleContact('email')}
                  className="flex items-center space-x-3 w-full p-3 rounded-lg border border-gray-200 hover:bg-gray-50 transition-colors"
                >
                  <Mail className="w-4 h-4 text-primary" />
                  <span className="text-gray-900">{property.manager.email}</span>
                </button>
              )}
            </div>

            <Button 
              variant="outline" 
              className="w-full"
              onClick={() => handleContact('email')}
            >
              <MessageCircle className="w-4 h-4 mr-2" />
              Send Message
            </Button>
          </div>
        ) : (
          <div className="text-center py-4">
            <p className="text-gray-500">Contact information not available</p>
          </div>
        )}
      </div>

      {/* Property Quick Facts */}
      <div className="bg-white rounded-lg p-6 shadow-sm border border-gray-200">
        <h3 className="text-lg font-semibold text-gray-900 mb-4">Quick Facts</h3>
        <div className="space-y-3 text-sm">
          <div className="flex justify-between">
            <span className="text-gray-600">Property Type</span>
            <span className="font-medium text-gray-900 capitalize">
              {property.property_type}
            </span>
          </div>
          
          <div className="flex justify-between">
            <span className="text-gray-600">Availability</span>
            <span className={`font-medium capitalize ${
              property.availability_status === 'available' 
                ? 'text-green-600' 
                : 'text-red-600'
            }`}>
              {property.availability_status || 'Available'}
            </span>
          </div>
          
          {property.lease_term_months && (
            <div className="flex justify-between">
              <span className="text-gray-600">Lease Term</span>
              <span className="font-medium text-gray-900">
                {property.lease_term_months} months
              </span>
            </div>
          )}
          
          {property.security_deposit && (
            <div className="flex justify-between">
              <span className="text-gray-600">Security Deposit</span>
              <span className="font-medium text-gray-900">
                ${property.security_deposit.toLocaleString()}
              </span>
            </div>
          )}
        </div>
      </div>
    </div>
  );
};

export default ContactWidget;