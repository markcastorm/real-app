"use client";

import React from "react";
import { useAuth } from "@/app/(auth)/authProvider";
import { useGetTenantFavoritesQuery, useToggleFavoriteMutation } from "@/state/api";
import Card from "@/components/Card";
import Header from "@/components/Header";
import Loading from "@/components/Loading";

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
      <div className="dashboard-container">
        <div className="text-center py-8">
          <p className="text-red-500">Error loading favorites</p>
        </div>
      </div>
    );
  }

  return (
    <div className="dashboard-container">
      <Header name="Your Favorite Properties" />
      
      {favorites && favorites.length > 0 ? (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6 mt-6">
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
            <svg
              className="mx-auto h-12 w-12 text-gray-400"
              fill="none"
              viewBox="0 0 24 24"
              stroke="currentColor"
            >
              <path
                strokeLinecap="round"
                strokeLinejoin="round"
                strokeWidth={2}
                d="M4.318 6.318a4.5 4.5 0 000 6.364L12 20.364l7.682-7.682a4.5 4.5 0 00-6.364-6.364L12 7.636l-1.318-1.318a4.5 4.5 0 00-6.364 0z"
              />
            </svg>
          </div>
          <h3 className="text-lg font-medium text-gray-900 mb-2">
            No favorites yet
          </h3>
          <p className="text-gray-500 mb-6">
            Start browsing properties and add them to your favorites.
          </p>
          <a
            href="/tenants/residences"
            className="inline-flex items-center px-4 py-2 border border-transparent text-sm font-medium rounded-md shadow-sm text-white bg-primary hover:bg-primary/90"
          >
            Browse Properties
          </a>
        </div>
      )}
    </div>
  );
};

export default FavoritesPage;