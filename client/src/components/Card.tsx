import { Bath, Bed, Heart, House, Star } from "lucide-react";
import Image from "next/image";
import Link from "next/link";
import React, { useState } from "react";

interface Property {
  id: number;
  name: string;
  description: string;
  pricePerMonth: number;
  securityDeposit: number;
  applicationFee: number;
  photoUrls: string[];
  amenities: string[];
  highlights: string[];
  isPetsAllowed: boolean;
  isParkingIncluded: boolean;
  beds: number;
  baths: number;
  squareFeet: number;
  propertyType: string;
  postedDate: string;
  averageRating: number;
  numberOfReviews: number;
  location?: {
    id: number;
    address: string;
    city: string;
    state: string;
    country: string;
    postalCode: string;
    latitude?: number;
    longitude?: number;
  };
  manager?: {
    id: number;
    name: string;
    email: string;
    phoneNumber: string;
  };
}

interface CardProps {
  property: Property;
  isFavorite: boolean;
  onFavoriteToggle: () => void;
  showFavoriteButton?: boolean;
  propertyLink?: string;
}

const Card: React.FC<CardProps> = ({
  property,
  isFavorite,
  onFavoriteToggle,
  showFavoriteButton = true,
  propertyLink,
}) => {
  const [imgSrc, setImgSrc] = useState(
    property.photoUrls?.[0] || "/placeholder.jpg"
  );

  const CardContent = () => (
    <div className="bg-white rounded-xl overflow-hidden shadow-lg w-full mb-5 hover:shadow-xl transition-shadow duration-300">
      <div className="relative">
        <div className="w-full h-48 relative">
          <Image
            src={imgSrc}
            alt={property.name}
            fill
            className="object-cover"
            sizes="(max-width: 768px) 100vw, (max-width: 1200px) 50vw, 33vw"
            onError={() => setImgSrc("/placeholder.jpg")}
          />
        </div>
        <div className="absolute bottom-4 left-4 flex gap-2">
          <div className="bg-white px-2 py-1 rounded text-sm font-medium flex items-center gap-1">
            <Bed size={16} />
            {property.beds}
          </div>
          <div className="bg-white px-2 py-1 rounded text-sm font-medium flex items-center gap-1">
            <Bath size={16} />
            {property.baths}
          </div>
          <div className="bg-white px-2 py-1 rounded text-sm font-medium flex items-center gap-1">
            <House size={16} />
            {property.squareFeet}
          </div>
        </div>
        {showFavoriteButton && (
          <button
            onClick={(e) => {
              e.preventDefault();
              e.stopPropagation();
              onFavoriteToggle();
            }}
            className="absolute top-4 right-4 bg-white p-2 rounded-full shadow-lg hover:bg-gray-50 transition-colors"
          >
            <Heart
              size={20}
              className={isFavorite ? "fill-red-500 text-red-500" : "text-gray-600"}
            />
          </button>
        )}
      </div>
      <div className="p-4">
        <div className="flex justify-between items-start mb-2">
          <h3 className="text-lg font-semibold text-gray-900 line-clamp-1">
            {property.name}
          </h3>
          <div className="flex items-center gap-1 text-sm text-gray-600">
            <Star size={16} className="fill-yellow-400 text-yellow-400" />
            {property.averageRating || 0}
            <span className="text-gray-400">({property.numberOfReviews || 0})</span>
          </div>
        </div>
        
        <p className="text-gray-600 text-sm mb-3 line-clamp-2">
          {property.location?.address}, {property.location?.city}, {property.location?.state}
        </p>
        
        <div className="flex justify-between items-center">
          <div>
            <p className="text-2xl font-bold text-primary">
              ${property.pricePerMonth.toLocaleString()}
              <span className="text-sm font-normal text-gray-600">/month</span>
            </p>
            <p className="text-sm text-gray-500">
              ${property.securityDeposit.toLocaleString()} deposit
            </p>
          </div>
          <div className="text-right">
            <p className="text-sm text-gray-600 capitalize">{property.propertyType}</p>
            <p className="text-xs text-gray-400">
              Posted {new Date(property.postedDate).toLocaleDateString()}
            </p>
          </div>
        </div>
        
        {property.amenities && property.amenities.length > 0 && (
          <div className="mt-3 flex flex-wrap gap-1">
            {property.amenities.slice(0, 3).map((amenity, index) => (
              <span
                key={index}
                className="bg-gray-100 text-gray-700 px-2 py-1 rounded-full text-xs"
              >
                {amenity}
              </span>
            ))}
            {property.amenities.length > 3 && (
              <span className="bg-gray-100 text-gray-700 px-2 py-1 rounded-full text-xs">
                +{property.amenities.length - 3} more
              </span>
            )}
          </div>
        )}
      </div>
    </div>
  );

  if (propertyLink) {
    return (
      <Link href={propertyLink} className="block">
        <CardContent />
      </Link>
    );
  }

  return <CardContent />;
};

export default Card;