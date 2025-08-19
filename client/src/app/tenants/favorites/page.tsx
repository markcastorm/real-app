"use client";

import React from "react";
import { useAuth } from "@/app/(auth)/authProvider";
import { useGetTenantFavoritesQuery, useToggleFavoriteMutation } from "@/state/api";
import Card from "@/components/Card";
import Loading from "@/components/Loading";
import Link from "next/link";
import { Heart } from "lucide-react";

const FavoritesPage = () => {
  const { user } = useAuth();
  const [toggleFavorite] = useToggleFavoriteMutation();
  
  const { data: favorites, isLoading, error } = useGetTenantFavoritesQuery();

  const handleFavoriteToggle = async (propertyId: number) => {
    try {
      await toggleFavorite({ propertyId }).unwrap();
    } catch (error) {
      console.error('Error toggling favorite:', error);
      alert('Error updating favorite. Please try again.');
    }
  };

  if (isLoading) return <Loading />;

  if (error) {
    return (
      <div className="min-h-screen bg-gray-50">
        <div className="text-center py-8">
          <p className="text-red-500">Error loading favorites</p>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      <div className="bg-white border-b border-gray-200 px-6 py-4">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-3">
            <div className="p-2 bg-red-100 rounded-lg">
              <Heart className="h-6 w-6 text-red-600" />
            </div>
            <div>
              <h1 className="text-2xl font-semibold text-gray-900">Your Favorite Properties</h1>
              <p className="text-gray-600">Properties you've saved for later</p>
            </div>
          </div>
          {favorites && favorites.length > 0 && (
            <div className="text-sm text-gray-500">
              {favorites.length} favorite{favorites.length !== 1 ? 's' : ''}
            </div>
          )}
        </div>
      </div>

      {/* Content */}
      <div className="p-6">
        {favorites && favorites.length > 0 ? (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
            {favorites.map((favorite: any) => (
              <Card
                key={favorite.id}
                property={favorite.property}
                isFavorite={true}
                onFavoriteToggle={() => handleFavoriteToggle(favorite.property.id)}
                propertyLink={`/properties/${favorite.property.id}`}
              />
            ))}
          </div>
        ) : (
          <div className="text-center py-12">
            <div className="text-gray-500 mb-4">
              <Heart className="mx-auto h-12 w-12 text-gray-400" />
            </div>
            <h3 className="text-lg font-medium text-gray-900 mb-2">
              No favorites yet
            </h3>
            <p className="text-gray-500 mb-6">
              Start browsing properties and add them to your favorites.
            </p>
            <Link
              href="/tenants/residences"
              className="inline-flex items-center px-4 py-2 border border-transparent text-sm font-medium rounded-lg shadow-sm text-white bg-gray-900 hover:bg-gray-800 transition-colors"
            >
              Browse Properties
            </Link>
          </div>
        )}
      </div>
    </div>
  );
};

export default FavoritesPage;