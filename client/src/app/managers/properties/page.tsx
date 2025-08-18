"use client";

import React, { useState } from "react";
import { useAuth } from "@/app/(auth)/authProvider";
import { useGetManagerPropertiesQuery } from "@/state/api";
import Card from "@/components/Card";
import Header from "@/components/Header";
import Loading from "@/components/Loading";
import { Plus, Search, Filter, Building, DollarSign, Users, Eye } from "lucide-react";
import Link from "next/link";

const ManagerPropertiesPage = () => {
  const { user } = useAuth();
  const [searchTerm, setSearchTerm] = useState("");
  
  const { data: properties, isLoading, error } = useGetManagerPropertiesQuery(
    user?.cognitoInfo?.userId || "",
    { skip: !user?.cognitoInfo?.userId }
  );

  const filteredProperties = properties?.filter(property =>
    property.title?.toLowerCase().includes(searchTerm.toLowerCase()) ||
    property.location?.address?.toLowerCase().includes(searchTerm.toLowerCase())
  ) || [];

  if (isLoading) return <Loading />;

  if (error) {
    return (
      <div className="dashboard-container">
        <div className="text-center py-8">
          <p className="text-red-500">Error loading properties</p>
        </div>
      </div>
    );
  }

  return (
    <div className="dashboard-container bg-gray-50 min-h-screen">
      {/* Header with tabs */}
      <div className="bg-white border-b border-gray-200 px-6 py-4">
        <div className="flex items-center justify-between mb-4">
          <h1 className="text-2xl font-semibold text-gray-900">Properties</h1>
          <Link
            href="/managers/newproperty"
            className="flex items-center gap-2 px-4 py-2 bg-gray-900 text-white rounded-lg hover:bg-gray-800 transition-colors"
          >
            <Plus className="h-4 w-4" />
            Add Property
          </Link>
        </div>
        
        {/* Property Status Tabs */}
        <div className="flex items-center gap-6">
          <button className="text-primary font-medium border-b-2 border-primary pb-2">
            All Property
          </button>
          <button className="text-gray-600 hover:text-gray-900 pb-2">
            Active
          </button>
          <button className="text-gray-600 hover:text-gray-900 pb-2">
            Inactive
          </button>
        </div>
      </div>

      {/* Filters */}
      <div className="bg-white border-b border-gray-200 px-6 py-4">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-4">
            <button className="flex items-center gap-2 px-3 py-2 border border-gray-300 rounded-lg hover:bg-gray-50">
              <Filter className="h-4 w-4" />
              Filter
            </button>
            <div className="relative">
              <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 text-gray-400 h-4 w-4" />
              <input
                type="text"
                placeholder="Bali, Indonesia"
                value={searchTerm}
                onChange={(e) => setSearchTerm(e.target.value)}
                className="w-64 pl-10 pr-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary focus:border-transparent"
              />
            </div>
            <select className="px-3 py-2 border border-gray-300 rounded-lg">
              <option>Price</option>
              <option>Low to High</option>
              <option>High to Low</option>
            </select>
            <select className="px-3 py-2 border border-gray-300 rounded-lg">
              <option>Beds/Baths</option>
              <option>1 Bed</option>
              <option>2 Beds</option>
              <option>3+ Beds</option>
            </select>
            <select className="px-3 py-2 border border-gray-300 rounded-lg">
              <option>Home Type</option>
              <option>Villa</option>
              <option>Apartment</option>
              <option>House</option>
            </select>
          </div>
          
          <div className="flex items-center gap-2">
            <button className="flex items-center gap-2 px-3 py-2 border border-gray-300 rounded-lg hover:bg-gray-50">
              Sort
              <svg className="h-4 w-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M7 16V4m0 0L3 8m4-4l4 4m6 0v12m0 0l4-4m-4 4l-4-4" />
              </svg>
            </button>
            <div className="flex border border-gray-300 rounded-lg">
              <button className="p-2 bg-gray-100 border-r border-gray-300">
                <svg className="h-4 w-4" fill="currentColor" viewBox="0 0 20 20">
                  <path d="M5 3a2 2 0 00-2 2v2a2 2 0 002 2h2a2 2 0 002-2V5a2 2 0 00-2-2H5zM5 11a2 2 0 00-2 2v2a2 2 0 002 2h2a2 2 0 002-2v-2a2 2 0 00-2-2H5zM11 5a2 2 0 012-2h2a2 2 0 012 2v2a2 2 0 01-2 2h-2a2 2 0 01-2-2V5zM11 13a2 2 0 012-2h2a2 2 0 012 2v2a2 2 0 01-2 2h-2a2 2 0 01-2-2v-2z" />
                </svg>
              </button>
              <button className="p-2 hover:bg-gray-50">
                <svg className="h-4 w-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 6h16M4 10h16M4 14h16M4 18h16" />
                </svg>
              </button>
            </div>
          </div>
        </div>
      </div>

      {/* Properties Grid */}
      <div className="p-6">
        {filteredProperties.length > 0 ? (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
            {filteredProperties.map((property: any) => (
              <div key={property.id} className="bg-white rounded-lg overflow-hidden shadow-sm border border-gray-200 hover:shadow-md transition-shadow">
                {/* Property Image */}
                <div className="relative">
                  <img 
                    src="/api/placeholder/300/200" 
                    alt={property.title || "Property"} 
                    className="w-full h-48 object-cover"
                  />
                  
                  {/* Badges */}
                  <div className="absolute top-3 left-3 flex gap-2">
                    <span className="px-2 py-1 bg-gray-800 text-white text-xs rounded">
                      Superhost
                    </span>
                    <span className="px-2 py-1 bg-gray-800 text-white text-xs rounded">
                      Self Check-in
                    </span>
                  </div>
                  
                  {/* Heart/Favorite Icon */}
                  <button className="absolute top-3 right-3 p-2 bg-white rounded-full shadow-sm hover:shadow-md">
                    <svg className="h-4 w-4 text-gray-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4.318 6.318a4.5 4.5 0 000 6.364L12 20.364l7.682-7.682a4.5 4.5 0 00-6.364-6.364L12 7.636l-1.318-1.318a4.5 4.5 0 00-6.364 0z" />
                    </svg>
                  </button>
                </div>

                {/* Property Details */}
                <div className="p-4">
                  <div className="flex items-start justify-between mb-2">
                    <h3 className="font-semibold text-gray-900 text-lg">
                      {property.title || "Sunset Private Villa in Kuta Bali"}
                    </h3>
                    <div className="flex items-center gap-1 text-sm">
                      <svg className="h-4 w-4 text-yellow-400 fill-current" viewBox="0 0 20 20">
                        <path d="M9.049 2.927c.3-.921 1.603-.921 1.902 0l1.07 3.292a1 1 0 00.95.69h3.462c.969 0 1.371 1.24.588 1.81l-2.8 2.034a1 1 0 00-.364 1.118l1.07 3.292c.3.921-.755 1.688-1.54 1.118l-2.8-2.034a1 1 0 00-1.175 0l-2.8 2.034c-.784.57-1.838-.197-1.539-1.118l1.07-3.292a1 1 0 00-.364-1.118L2.98 8.72c-.783-.57-.38-1.81.588-1.81h3.461a1 1 0 00.951-.69l1.07-3.292z" />
                      </svg>
                      <span className="font-medium">4.8</span>
                      <span className="text-gray-500">(347 Reviews)</span>
                    </div>
                  </div>
                  
                  <p className="text-gray-600 text-sm mb-3">
                    {property.location?.address || "Kuta Selatan, Bali, Indonesia"}
                  </p>
                  
                  <div className="flex items-center justify-between text-sm text-gray-600 mb-3">
                    <div className="flex items-center gap-4">
                      <div className="flex items-center gap-1">
                        <svg className="h-4 w-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M3 7v10a2 2 0 002 2h14a2 2 0 002-2V9a2 2 0 00-2-2H5a2 2 0 00-2-2V7" />
                        </svg>
                        <span>2 Bed</span>
                      </div>
                      <div className="flex items-center gap-1">
                        <svg className="h-4 w-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M8 14v3m4-3v3m4-3v3M3 21h18M3 10h18M3 7l9-4 9 4M4 10v11M20 10v11" />
                        </svg>
                        <span>1 Bath</span>
                      </div>
                      <div className="flex items-center gap-1">
                        <svg className="h-4 w-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M17 20h5v-2a3 3 0 00-5.356-1.857M17 20H7m10 0v-2c0-.656-.126-1.283-.356-1.857M7 20H2v-2a3 3 0 015.356-1.857M7 20v-2c0-.656.126-1.283.356-1.857m0 0a5.002 5.002 0 019.288 0M15 7a3 3 0 11-6 0 3 3 0 016 0zm6 3a2 2 0 11-4 0 2 2 0 014 0zM7 10a2 2 0 11-4 0 2 2 0 014 0z" />
                        </svg>
                        <span>Pool</span>
                      </div>
                    </div>
                  </div>
                  
                  <div className="flex items-center justify-between">
                    <div>
                      <span className="text-xl font-bold text-gray-900">
                        ${property.rent_amount || "530"}
                      </span>
                      <span className="text-gray-500 text-sm ml-1">night</span>
                    </div>
                    
                    <div className={`px-2 py-1 rounded-lg text-xs font-medium ${
                      property.availability_status === "available" 
                        ? "bg-green-100 text-green-800" 
                        : "bg-red-100 text-red-800"
                    }`}>
                      {property.availability_status || "Available"}
                    </div>
                  </div>
                </div>
              </div>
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
                d="M19 21V5a2 2 0 00-2-2H7a2 2 0 00-2 2v16m14 0h2m-2 0h-5m-9 0H3m2 0h5M9 7h1m-1 4h1m4-4h1m-1 4h1m-5 10v-5a1 1 0 011-1h2a1 1 0 011 1v5m-4 0h4"
              />
            </svg>
          </div>
          <h3 className="text-lg font-medium text-gray-900 mb-2">
            {searchTerm ? "No properties found" : "No properties yet"}
          </h3>
          <p className="text-gray-500 mb-6">
            {searchTerm 
              ? "Try adjusting your search criteria." 
              : "Start building your property portfolio by adding your first property."
            }
          </p>
          <Link
            href="/managers/newproperty"
            className="inline-flex items-center gap-2 px-4 py-2 border border-transparent text-sm font-medium rounded-md shadow-sm text-white bg-primary hover:bg-primary/90"
          >
            <Plus className="h-4 w-4" />
            Add Your First Property
          </Link>
        </div>
        )}
      </div>
    </div>
  );
};

export default ManagerPropertiesPage;