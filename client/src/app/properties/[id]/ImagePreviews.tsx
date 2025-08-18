"use client";

import { ChevronLeft, ChevronRight, Heart, Share } from "lucide-react";
import Image from "next/image";
import React, { useState } from "react";
import { useGetPropertyQuery } from "@/state/api";
import Loading from "@/components/Loading";

interface ImagePreviewsProps {
  propertyId: number;
}

const ImagePreviews: React.FC<ImagePreviewsProps> = ({ propertyId }) => {
  const [currentImageIndex, setCurrentImageIndex] = useState(0);
  const { data: property, isLoading, error } = useGetPropertyQuery(propertyId);

  // Default placeholder images if no property images
  const defaultImages = [
    "/placeholder-property-1.jpg",
    "/placeholder-property-2.jpg",
    "/placeholder-property-3.jpg"
  ];

  const images = property?.images && property.images.length > 0 
    ? property.images 
    : defaultImages;

  if (isLoading) {
    return (
      <div className="relative h-[400px] md:h-[500px] w-full bg-gray-200 flex items-center justify-center">
        <Loading />
      </div>
    );
  }

  if (error) {
    return (
      <div className="relative h-[400px] md:h-[500px] w-full bg-gray-200 flex items-center justify-center">
        <p className="text-gray-500">Unable to load property images</p>
      </div>
    );
  }

  const handlePrev = () => {
    setCurrentImageIndex((prev) => (prev === 0 ? images.length - 1 : prev - 1));
  };

  const handleNext = () => {
    setCurrentImageIndex((prev) => (prev === images.length - 1 ? 0 : prev + 1));
  };

  return (
    <div className="relative h-[400px] md:h-[500px] w-full overflow-hidden bg-gray-900">
      {/* Main Image Display */}
      <div className="relative w-full h-full">
        {images.map((image, index) => (
          <div
            key={index}
            className={`absolute inset-0 transition-opacity duration-500 ease-in-out ${
              index === currentImageIndex ? "opacity-100" : "opacity-0"
            }`}
          >
            <Image
              src={image}
              alt={`Property Image ${index + 1}`}
              fill
              priority={index === 0}
              className="object-cover"
              sizes="(max-width: 768px) 100vw, (max-width: 1200px) 100vw, 100vw"
            />
          </div>
        ))}
      </div>

      {/* Navigation Arrows */}
      {images.length > 1 && (
        <>
          <button
            onClick={handlePrev}
            className="absolute left-4 top-1/2 transform -translate-y-1/2 bg-black bg-opacity-50 hover:bg-opacity-70 p-3 rounded-full transition-all duration-200 focus:outline-none focus:ring-2 focus:ring-white focus:ring-opacity-50"
            aria-label="Previous image"
          >
            <ChevronLeft className="text-white h-6 w-6" />
          </button>
          <button
            onClick={handleNext}
            className="absolute right-4 top-1/2 transform -translate-y-1/2 bg-black bg-opacity-50 hover:bg-opacity-70 p-3 rounded-full transition-all duration-200 focus:outline-none focus:ring-2 focus:ring-white focus:ring-opacity-50"
            aria-label="Next image"
          >
            <ChevronRight className="text-white h-6 w-6" />
          </button>
        </>
      )}

      {/* Image Counter */}
      {images.length > 1 && (
        <div className="absolute bottom-4 left-1/2 transform -translate-x-1/2 bg-black bg-opacity-50 px-3 py-1 rounded-full">
          <span className="text-white text-sm">
            {currentImageIndex + 1} / {images.length}
          </span>
        </div>
      )}

      {/* Action Buttons */}
      <div className="absolute top-4 right-4 flex gap-2">
        <button className="bg-white bg-opacity-90 hover:bg-opacity-100 p-2 rounded-full transition-all duration-200 focus:outline-none focus:ring-2 focus:ring-primary">
          <Heart className="h-5 w-5 text-gray-700" />
        </button>
        <button className="bg-white bg-opacity-90 hover:bg-opacity-100 p-2 rounded-full transition-all duration-200 focus:outline-none focus:ring-2 focus:ring-primary">
          <Share className="h-5 w-5 text-gray-700" />
        </button>
      </div>

      {/* Image Thumbnails */}
      {images.length > 1 && (
        <div className="absolute bottom-4 left-4 flex gap-2 max-w-[calc(100%-8rem)] overflow-x-auto">
          {images.map((image, index) => (
            <button
              key={index}
              onClick={() => setCurrentImageIndex(index)}
              className={`relative w-16 h-12 flex-shrink-0 rounded overflow-hidden border-2 transition-all duration-200 ${
                index === currentImageIndex
                  ? "border-white border-opacity-100"
                  : "border-white border-opacity-50 hover:border-opacity-75"
              }`}
            >
              <Image
                src={image}
                alt={`Property thumbnail ${index + 1}`}
                fill
                className="object-cover"
                sizes="64px"
              />
            </button>
          ))}
        </div>
      )}
    </div>
  );
};

export default ImagePreviews;