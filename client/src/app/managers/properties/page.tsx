"use client";

import React, { useState } from "react";
import { useAuth } from "@/app/(auth)/authProvider";
import { useGetPropertiesQuery, useGetManagerPropertiesQuery } from "@/state/api";
import Loading from "@/components/Loading";
import SearchModal from "@/components/SearchModal";
import { 
  Search, 
  Filter, 
  ChevronDown, 
  Star,
  Bed,
  Bath,
  Waves,
  Grid3X3,
  List,
  ArrowUpDown
} from "lucide-react";

interface SearchFilters {
  search: string;
  location: string;
  minPrice: string;
  maxPrice: string;
  bedrooms: string;
  bathrooms: string;
  homeType: string;
}

const PropertiesPage = () => {
  const { user } = useAuth();
  const [showSearchModal, setShowSearchModal] = useState(false);
  const [viewMode, setViewMode] = useState<'grid' | 'list'>('grid');
  const [sortBy, setSortBy] = useState('newest');
  
  // Filter states
  const [locationFilter, setLocationFilter] = useState('Bali, Indonesia');
  const [priceFilter, setPriceFilter] = useState('');
  const [bedsFilter, setBedsFilter] = useState('');
  const [bathsFilter, setBathsFilter] = useState('');
  const [homeTypeFilter, setHomeTypeFilter] = useState('');

  // API filters
  const apiFilters = {
    search: locationFilter || undefined,
    location: locationFilter || undefined,
    priceMin: priceFilter ? parseFloat(priceFilter.split('-')[0]) : undefined,
    priceMax: priceFilter ? parseFloat(priceFilter.split('-')[1]) : undefined,
    beds: bedsFilter ? parseInt(bedsFilter) : undefined,
    baths: bathsFilter ? parseFloat(bathsFilter) : undefined,
    propertyType: homeTypeFilter || undefined,
  };

  const cleanApiFilters = Object.fromEntries(
    Object.entries(apiFilters).filter(([_, value]) => value !== undefined)
  );

  const { data: allProperties, isLoading, error } = useGetManagerPropertiesQuery();

  // Apply local filtering
  const properties = allProperties?.filter(property => {
    const locationMatch = !locationFilter || 
      property.location?.city?.toLowerCase().includes(locationFilter.toLowerCase()) ||
      property.location?.state?.toLowerCase().includes(locationFilter.toLowerCase()) ||
      property.location?.country?.toLowerCase().includes(locationFilter.toLowerCase()) ||
      property.name?.toLowerCase().includes(locationFilter.toLowerCase());
    
    const priceMatch = !priceFilter || 
      (priceFilter.includes('-') && 
        property.pricePerMonth >= parseFloat(priceFilter.split('-')[0]) && 
        property.pricePerMonth <= parseFloat(priceFilter.split('-')[1]));
    
    const bedsMatch = !bedsFilter || property.beds >= parseInt(bedsFilter);
    const bathsMatch = !bathsFilter || property.baths >= parseFloat(bathsFilter);
    const typeMatch = !homeTypeFilter || property.propertyType === homeTypeFilter;
    
    return locationMatch && priceMatch && bedsMatch && bathsMatch && typeMatch;
  }) || [];

  const handleSearch = (filters: SearchFilters) => {
    setLocationFilter(filters.location);
    setPriceFilter(filters.minPrice && filters.maxPrice ? `${filters.minPrice}-${filters.maxPrice}` : '');
    setBedsFilter(filters.bedrooms);
    setBathsFilter(filters.bathrooms);
    setHomeTypeFilter(filters.homeType);
    setShowSearchModal(false);
  };

  if (isLoading) return <Loading />;

  if (error) {
    return (
      <div className="min-h-screen bg-white">
        <div className="text-center py-8">
          <p className="text-red-500">Error loading properties</p>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-white">
      {/* Filter Bar */}
      <div className="sticky top-0 z-40 bg-white border-b border-gray-200 px-6 py-4">
        <div className="flex items-center justify-between gap-4">
          {/* Left: Filter Controls */}
          <div className="flex items-center gap-3">
            {/* Filter Button */}
            <button className="flex items-center gap-2 px-4 py-2 border border-gray-300 rounded-lg hover:border-gray-400 transition-colors">
              <Filter className="h-4 w-4" />
              <span className="font-medium">Filter</span>
            </button>

            {/* Location Search */}
            <div className="relative">
              <button 
                onClick={() => setShowSearchModal(true)}
                className="flex items-center gap-2 px-4 py-2 border border-gray-300 rounded-lg hover:border-gray-400 transition-colors min-w-[200px] justify-between"
              >
                <div className="flex items-center gap-2">
                  <Search className="h-4 w-4 text-gray-400" />
                  <span className="text-gray-700">{locationFilter || 'Location'}</span>
                </div>
                <ChevronDown className="h-4 w-4 text-gray-400" />
              </button>
            </div>

            {/* Price Filter */}
            <div className="relative">
              <select 
                value={priceFilter}
                onChange={(e) => setPriceFilter(e.target.value)}
                className="appearance-none px-4 py-2 border border-gray-300 rounded-lg hover:border-gray-400 transition-colors pr-8 bg-white"
              >
                <option value="">Price</option>
                <option value="0-100">$0 - $100</option>
                <option value="100-200">$100 - $200</option>
                <option value="200-300">$200 - $300</option>
                <option value="300-500">$300 - $500</option>
                <option value="500-1000">$500+</option>
              </select>
              <ChevronDown className="absolute right-2 top-1/2 transform -translate-y-1/2 h-4 w-4 text-gray-400 pointer-events-none" />
            </div>

            {/* Beds/Baths Filter */}
            <div className="relative">
              <select 
                value={bedsFilter}
                onChange={(e) => setBedsFilter(e.target.value)}
                className="appearance-none px-4 py-2 border border-gray-300 rounded-lg hover:border-gray-400 transition-colors pr-8 bg-white"
              >
                <option value="">Beds/Baths</option>
                <option value="1">1+ Bed</option>
                <option value="2">2+ Beds</option>
                <option value="3">3+ Beds</option>
                <option value="4">4+ Beds</option>
              </select>
              <ChevronDown className="absolute right-2 top-1/2 transform -translate-y-1/2 h-4 w-4 text-gray-400 pointer-events-none" />
            </div>

            {/* Home Type Filter */}
            <div className="relative">
              <select 
                value={homeTypeFilter}
                onChange={(e) => setHomeTypeFilter(e.target.value)}
                className="appearance-none px-4 py-2 border border-gray-300 rounded-lg hover:border-gray-400 transition-colors pr-8 bg-white"
              >
                <option value="">Home Type</option>
                <option value="Apartment">Apartment</option>
                <option value="House">House</option>
                <option value="Villa">Villa</option>
                <option value="Townhouse">Townhouse</option>
                <option value="Cottage">Cottage</option>
              </select>
              <ChevronDown className="absolute right-2 top-1/2 transform -translate-y-1/2 h-4 w-4 text-gray-400 pointer-events-none" />
            </div>
          </div>

          {/* Right: Sort and View Controls */}
          <div className="flex items-center gap-3">
            {/* Sort Dropdown */}
            <div className="relative">
              <select 
                value={sortBy}
                onChange={(e) => setSortBy(e.target.value)}
                className="appearance-none px-4 py-2 border border-gray-300 rounded-lg hover:border-gray-400 transition-colors pr-8 bg-white"
              >
                <option value="newest">Sort</option>
                <option value="price-low">Price: Low to High</option>
                <option value="price-high">Price: High to Low</option>
                <option value="rating">Highest Rated</option>
                <option value="newest">Newest First</option>
              </select>
              <div className="absolute right-2 top-1/2 transform -translate-y-1/2 flex items-center gap-1 pointer-events-none">
                <ArrowUpDown className="h-3 w-3 text-gray-400" />
                <ChevronDown className="h-3 w-3 text-gray-400" />
              </div>
            </div>

            {/* View Mode Toggle */}
            <div className="flex items-center border border-gray-300 rounded-lg">
              <button
                onClick={() => setViewMode('grid')}
                className={`p-2 ${viewMode === 'grid' ? 'bg-gray-100' : 'hover:bg-gray-50'} transition-colors rounded-l-lg`}
              >
                <Grid3X3 className="h-4 w-4" />
              </button>
              <button
                onClick={() => setViewMode('list')}
                className={`p-2 ${viewMode === 'list' ? 'bg-gray-100' : 'hover:bg-gray-50'} transition-colors rounded-r-lg border-l border-gray-300`}
              >
                <List className="h-4 w-4" />
              </button>
            </div>
          </div>
        </div>
      </div>

      {/* Properties Grid */}
      <div className="px-6 py-6">
        {properties && properties.length > 0 ? (
          <div className={`grid gap-6 ${viewMode === 'grid' ? 'grid-cols-1 md:grid-cols-2 lg:grid-cols-3' : 'grid-cols-1'}`}>
            {properties.map((property: any) => (
              <PropertyCard key={property.id} property={property} viewMode={viewMode} />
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
            <h3 className="text-lg font-medium text-gray-900 mb-2">No properties found</h3>
            <p className="text-gray-500 mb-6">Try adjusting your search criteria.</p>
            <button
              onClick={() => setShowSearchModal(true)}
              className="inline-flex items-center gap-2 px-4 py-2 bg-gray-900 text-white rounded-lg hover:bg-gray-800"
            >
              <Search className="h-4 w-4" />
              Adjust Search
            </button>
          </div>
        )}
      </div>

      {/* Search Modal */}
      <SearchModal
        isOpen={showSearchModal}
        onClose={() => setShowSearchModal(false)}
        onSearch={handleSearch}
        initialFilters={{
          search: '',
          location: locationFilter,
          minPrice: priceFilter ? priceFilter.split('-')[0] : '',
          maxPrice: priceFilter ? priceFilter.split('-')[1] : '',
          bedrooms: bedsFilter,
          bathrooms: bathsFilter,
          homeType: homeTypeFilter,
        }}
      />
    </div>
  );
};

// Property Card Component matching BASECLUB design
const PropertyCard: React.FC<{ property: any; viewMode: 'grid' | 'list' }> = ({ property, viewMode }) => {
  const isListView = viewMode === 'list';
  
  return (
    <div className={`bg-white rounded-lg overflow-hidden group cursor-pointer ${isListView ? 'flex gap-4' : ''}`}>
      {/* Property Image */}
      <div className={`relative ${isListView ? 'w-80 h-48 flex-shrink-0' : 'w-full h-48'}`}>
        <img
          src={(() => {
            // Handle both string and array formats for photoUrls
            let photoUrls = property.photoUrls || property.photo_urls;
            if (typeof photoUrls === 'string') {
              try {
                photoUrls = JSON.parse(photoUrls);
              } catch {
                photoUrls = [photoUrls];
              }
            }
            return Array.isArray(photoUrls) && photoUrls.length > 0 ? photoUrls[0] : '/placeholder.jpg';
          })()}
          alt={property.name}
          className="w-full h-full object-cover"
        />
        
        {/* Badges */}
        <div className="absolute top-3 left-3 flex gap-2">
          <span className="bg-white text-gray-800 px-2 py-1 rounded-md text-xs font-medium">
            Superhost
          </span>
          <span className="bg-white text-gray-800 px-2 py-1 rounded-md text-xs font-medium">
            Self Check-in
          </span>
        </div>

        {/* Amenity Icons */}
        <div className="absolute bottom-3 left-3 flex gap-2">
          <div className="bg-white/90 backdrop-blur-sm px-2 py-1 rounded-md flex items-center gap-1">
            <Bed className="h-3 w-3" />
            <span className="text-xs font-medium">{property.beds} Bed</span>
          </div>
          <div className="bg-white/90 backdrop-blur-sm px-2 py-1 rounded-md flex items-center gap-1">
            <Bath className="h-3 w-3" />
            <span className="text-xs font-medium">{property.baths} Bath</span>
          </div>
          {property.amenities?.includes('Pool') && (
            <div className="bg-white/90 backdrop-blur-sm px-2 py-1 rounded-md flex items-center gap-1">
              <Waves className="h-3 w-3" />
              <span className="text-xs font-medium">Pool</span>
            </div>
          )}
        </div>
      </div>

      {/* Property Details */}
      <div className={`p-4 flex-1 ${isListView ? 'flex flex-col justify-between' : ''}`}>
        <div>
          {/* Title and Location */}
          <h3 className="font-semibold text-gray-900 mb-1 line-clamp-1">
            {property.name}
          </h3>
          <p className="text-gray-600 text-sm mb-2">
            {property.location?.city}, {property.location?.state}, {property.location?.country}
          </p>

          {/* Rating */}
          <div className="flex items-center gap-1 mb-3">
            <Star className="h-4 w-4 fill-yellow-400 text-yellow-400" />
            <span className="text-sm font-medium">
              {property.averageRating || 4.8}
            </span>
            <span className="text-sm text-gray-500">
              ({property.numberOfReviews || 0} Reviews)
            </span>
          </div>
        </div>

        {/* Price */}
        <div className="flex items-baseline justify-between">
          <div>
            <span className="text-lg font-bold text-gray-900">
              ${property.pricePerMonth}
            </span>
            <span className="text-gray-600 text-sm ml-1">night</span>
          </div>
          {!isListView && (
            <span className="text-sm text-gray-500">
              Rented for 2 days
            </span>
          )}
        </div>

        {isListView && (
          <div className="mt-2 text-sm text-gray-500">
            Rented for 2 days
          </div>
        )}
      </div>
    </div>
  );
};

export default PropertiesPage;