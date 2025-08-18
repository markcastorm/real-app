"use client";

import { useParams } from "next/navigation";
import React, { useState } from "react";
import { useAuth } from "@/app/(auth)/authProvider";
import ImagePreviews from "./ImagePreviews";
import PropertyOverview from "./PropertyOverview";
import PropertyDetails from "./PropertyDetails";
import PropertyLocation from "./PropertyLocation";
import ContactWidget from "./ContactWidget";
import ApplicationModal from "./ApplicationModal";
import Loading from "@/components/Loading";

const PropertyDetailPage = () => {
  const { id } = useParams();
  const propertyId = Number(id);
  const [isApplicationModalOpen, setIsApplicationModalOpen] = useState(false);
  const { user, isAuthenticated } = useAuth();

  if (!propertyId || isNaN(propertyId)) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="text-center">
          <h1 className="text-2xl font-bold text-gray-900 mb-2">Property Not Found</h1>
          <p className="text-gray-600">The property you're looking for doesn't exist.</p>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Image Gallery */}
      <ImagePreviews propertyId={propertyId} />
      
      {/* Main Content */}
      <div className="max-w-7xl mx-auto px-4 py-8">
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
          {/* Left Column - Property Details */}
          <div className="lg:col-span-2 space-y-8">
            <PropertyOverview propertyId={propertyId} />
            <PropertyDetails propertyId={propertyId} />
            <PropertyLocation propertyId={propertyId} />
          </div>

          {/* Right Column - Contact & Actions */}
          <div className="lg:col-span-1">
            <div className="sticky top-4">
              <ContactWidget 
                propertyId={propertyId}
                onOpenApplication={() => setIsApplicationModalOpen(true)} 
              />
            </div>
          </div>
        </div>
      </div>

      {/* Application Modal */}
      {isAuthenticated && user && (
        <ApplicationModal
          isOpen={isApplicationModalOpen}
          onClose={() => setIsApplicationModalOpen(false)}
          propertyId={propertyId}
          userId={user.id}
        />
      )}
    </div>
  );
};

export default PropertyDetailPage;