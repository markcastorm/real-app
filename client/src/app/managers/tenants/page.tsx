"use client";

import React, { useState } from "react";
import { useAuth } from "@/app/(auth)/authProvider";
import Header from "@/components/Header";
import Loading from "@/components/Loading";
import { 
  Users, 
  Phone, 
  Mail, 
  MapPin, 
  Calendar,
  DollarSign,
  Search,
  Filter,
  Eye,
  MessageCircle
} from "lucide-react";

// Mock tenant data based on the screenshots
const mockTenants = [
  {
    id: 1,
    name: "Syarip Yunus",
    email: "syaripyunus@gmail.com", 
    phone: "+62 8533709677",
    avatar: "/api/placeholder/40/40",
    property: "Sunset Private Villa in Kuta Bali",
    location: "Kuta Selatan, Bali, Indonesia",
    startDate: "08/09/2024",
    endDate: "10/09/2024", 
    nextPayment: "10/09/2024",
    status: "Active Leases",
    rentAmount: "$530"
  },
  {
    id: 2,
    name: "Kimberly Rider", 
    email: "kimberly@gmail.com",
    phone: "+62 8533709677",
    avatar: "/api/placeholder/40/40",
    property: "Sunset Private Villa in Kuta Bali",
    location: "Kuta Selatan, Bali, Indonesia", 
    startDate: "08/09/2024",
    endDate: "10/09/2024",
    nextPayment: "10/09/2024",
    status: "Rental Application",
    rentAmount: "$530"
  },
  {
    id: 3,
    name: "John Doe",
    email: "kimberly@gmail.com", 
    phone: "+62 8533709677",
    avatar: "/api/placeholder/40/40",
    property: "Sunset Private Villa in Kuta Bali",
    location: "Kuta Selatan, Bali, Indonesia",
    startDate: "08/09/2024",
    endDate: "10/09/2024",
    nextPayment: "-",
    status: "Inactive Leases", 
    rentAmount: "$530"
  }
];

const TenantsPage = () => {
  const { user } = useAuth();
  const [searchTerm, setSearchTerm] = useState("");
  const [statusFilter, setStatusFilter] = useState("all");
  const [isLoading, setIsLoading] = useState(false);

  const filteredTenants = mockTenants.filter(tenant => {
    const matchesSearch = tenant.name.toLowerCase().includes(searchTerm.toLowerCase()) ||
                         tenant.email.toLowerCase().includes(searchTerm.toLowerCase()) ||
                         tenant.property.toLowerCase().includes(searchTerm.toLowerCase());
    const matchesStatus = statusFilter === "all" || tenant.status.toLowerCase().includes(statusFilter.toLowerCase());
    return matchesSearch && matchesStatus;
  });

  const getStatusBadge = (status: string) => {
    switch (status) {
      case "Active Leases":
        return "bg-green-100 text-green-800";
      case "Rental Application":
        return "bg-orange-100 text-orange-800";
      case "Inactive Leases":
        return "bg-red-100 text-red-800";
      default:
        return "bg-gray-100 text-gray-800";
    }
  };

  if (isLoading) return <Loading />;

  return (
    <div className="dashboard-container">
      <Header name="Tenants Management" />
      
      {/* Stats Cards */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-6 mt-6 mb-6">
        <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm font-medium text-gray-600">Total Tenants</p>
              <p className="text-2xl font-bold text-gray-900">{mockTenants.length}</p>
            </div>
            <div className="p-3 bg-blue-100 rounded-lg">
              <Users className="h-6 w-6 text-blue-600" />
            </div>
          </div>
        </div>

        <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm font-medium text-gray-600">Active Leases</p>
              <p className="text-2xl font-bold text-green-600">
                {mockTenants.filter(t => t.status === "Active Leases").length}
              </p>
            </div>
            <div className="p-3 bg-green-100 rounded-lg">
              <Calendar className="h-6 w-6 text-green-600" />
            </div>
          </div>
        </div>

        <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm font-medium text-gray-600">Applications</p>
              <p className="text-2xl font-bold text-orange-600">
                {mockTenants.filter(t => t.status === "Rental Application").length}
              </p>
            </div>
            <div className="p-3 bg-orange-100 rounded-lg">
              <MessageCircle className="h-6 w-6 text-orange-600" />
            </div>
          </div>
        </div>

        <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm font-medium text-gray-600">Monthly Revenue</p>
              <p className="text-2xl font-bold text-gray-900">$1,590</p>
            </div>
            <div className="p-3 bg-purple-100 rounded-lg">
              <DollarSign className="h-6 w-6 text-purple-600" />
            </div>
          </div>
        </div>
      </div>

      {/* Filters */}
      <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-4 mb-6">
        <div className="flex items-center gap-4">
          <div className="flex items-center gap-2">
            <Filter className="h-4 w-4 text-gray-500" />
            <span className="text-sm font-medium text-gray-700">Filters:</span>
          </div>
          
          <div className="relative flex-1 max-w-md">
            <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 text-gray-400 h-4 w-4" />
            <input
              type="text"
              placeholder="Search tenants..."
              value={searchTerm}
              onChange={(e) => setSearchTerm(e.target.value)}
              className="w-full pl-10 pr-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary focus:border-transparent"
            />
          </div>
          
          <select
            value={statusFilter}
            onChange={(e) => setStatusFilter(e.target.value)}
            className="px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary focus:border-transparent"
          >
            <option value="all">All Status</option>
            <option value="active">Active Leases</option>
            <option value="application">Applications</option>
            <option value="inactive">Inactive</option>
          </select>

          <div className="ml-auto text-sm text-gray-600">
            {filteredTenants.length} tenants
          </div>
        </div>
      </div>

      {/* Tenants List */}
      {filteredTenants.length > 0 ? (
        <div className="space-y-4">
          {filteredTenants.map((tenant) => (
            <div key={tenant.id} className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
              <div className="flex items-start justify-between">
                {/* Property and Tenant Info */}
                <div className="flex gap-4">
                  <img 
                    src="/api/placeholder/120/80" 
                    alt={tenant.property} 
                    className="w-20 h-16 rounded-lg object-cover"
                  />
                  <div>
                    <h3 className="text-lg font-semibold text-gray-900 mb-1">{tenant.property}</h3>
                    <p className="text-gray-600 flex items-center gap-1 mb-2">
                      <MapPin className="h-4 w-4" />
                      {tenant.location}
                    </p>
                    <div className="text-2xl font-bold text-gray-900">
                      {tenant.rentAmount} <span className="text-sm font-normal text-gray-500">night</span>
                    </div>
                    <p className="text-sm text-gray-500">Rented for 2 days</p>
                  </div>
                </div>

                {/* Status and Dates */}
                <div className="flex flex-col items-end gap-4">
                  <div className="flex flex-col items-end gap-2">
                    <span className="text-sm text-gray-600">Status</span>
                    <span className={`px-3 py-1 rounded-lg text-sm font-medium ${getStatusBadge(tenant.status)}`}>
                      {tenant.status}
                    </span>
                  </div>
                  
                  <div className="grid grid-cols-3 gap-4 text-sm">
                    <div className="text-right">
                      <div className="text-gray-600">Start Date</div>
                      <div className="font-medium">{tenant.startDate}</div>
                    </div>
                    <div className="text-right">
                      <div className="text-gray-600">End Date</div>
                      <div className="font-medium">{tenant.endDate}</div>
                    </div>
                    <div className="text-right">
                      <div className="text-gray-600">Next Payment</div>
                      <div className="font-medium">{tenant.nextPayment}</div>
                    </div>
                  </div>
                </div>

                {/* Tenant Details */}
                <div className="bg-gray-50 rounded-lg p-4 min-w-[250px]">
                  <h4 className="text-sm font-medium text-gray-900 mb-3">Renters</h4>
                  <div className="flex items-center gap-3">
                    <img 
                      src={tenant.avatar} 
                      alt={tenant.name}
                      className="w-10 h-10 rounded-full object-cover"
                    />
                    <div className="flex-1">
                      <p className="font-medium text-gray-900">{tenant.name}</p>
                      <div className="flex items-center gap-1 text-sm text-gray-600">
                        <Phone className="h-3 w-3" />
                        {tenant.phone}
                      </div>
                      <div className="flex items-center gap-1 text-sm text-gray-600">
                        <Mail className="h-3 w-3" />
                        {tenant.email}
                      </div>
                    </div>
                  </div>
                </div>

                {/* Action Buttons */}
                <div className="flex flex-col gap-2">
                  <button className="flex items-center gap-2 px-4 py-2 border border-gray-300 rounded-lg hover:bg-gray-50 transition-colors">
                    <Eye className="h-4 w-4" />
                    Detail Property
                  </button>
                  
                  {tenant.status === "Rental Application" && (
                    <div className="flex gap-2">
                      <button className="px-4 py-2 text-sm text-red-600 border border-red-300 rounded-lg hover:bg-red-50 transition-colors">
                        Denied
                      </button>
                      <button className="px-4 py-2 text-sm text-gray-600 border border-gray-300 rounded-lg hover:bg-gray-50 transition-colors">
                        Pending
                      </button>
                      <button className="px-4 py-2 text-sm text-white bg-gray-900 rounded-lg hover:bg-gray-800 transition-colors">
                        Approved
                      </button>
                    </div>
                  )}
                  
                  {tenant.status === "Inactive Leases" && (
                    <button className="px-4 py-2 text-sm text-white bg-gray-900 rounded-lg hover:bg-gray-800 transition-colors">
                      Contact User
                    </button>
                  )}
                </div>
              </div>
            </div>
          ))}
        </div>
      ) : (
        <div className="text-center py-12">
          <div className="text-gray-500 mb-4">
            <Users className="mx-auto h-12 w-12 text-gray-400" />
          </div>
          <h3 className="text-lg font-medium text-gray-900 mb-2">No tenants found</h3>
          <p className="text-gray-500">
            {searchTerm || statusFilter !== "all"
              ? "Try adjusting your search criteria."
              : "Tenants will appear here once they start renting your properties."
            }
          </p>
        </div>
      )}
    </div>
  );
};

export default TenantsPage;