"use client";

import React, { useState } from "react";
import { useAuth } from "@/app/(auth)/authProvider";
import { useGetManagerApplicationsQuery, useUpdateApplicationStatusMutation } from "@/state/api";
import Header from "@/components/Header";
import Loading from "@/components/Loading";
import { 
  FileText, 
  Calendar, 
  MapPin, 
  DollarSign, 
  User, 
  Clock, 
  CheckCircle, 
  XCircle, 
  AlertCircle,
  Filter,
  Eye,
  Phone,
  Mail,
  Search
} from "lucide-react";

const ManagerApplicationsPage = () => {
  const { user } = useAuth();
  const [statusFilter, setStatusFilter] = useState("all");
  const [propertyFilter, setPropertyFilter] = useState("all");
  
  const { data: applications, isLoading, error } = useGetManagerApplicationsQuery(
    user?.cognitoInfo?.userId || "",
    { skip: !user?.cognitoInfo?.userId }
  );

  const [updateStatus] = useUpdateApplicationStatusMutation();

  const filteredApplications = applications?.filter(app => {
    const statusMatch = statusFilter === "all" || app.status === statusFilter;
    const propertyMatch = propertyFilter === "all" || app.property_id.toString() === propertyFilter;
    return statusMatch && propertyMatch;
  }) || [];

  const handleStatusUpdate = async (applicationId: number, newStatus: string) => {
    try {
      await updateStatus({ id: applicationId, status: newStatus }).unwrap();
    } catch (err) {
      console.error("Failed to update application status:", err);
    }
  };

  const getStatusIcon = (status: string) => {
    switch (status.toLowerCase()) {
      case "approved":
        return <CheckCircle className="h-5 w-5 text-green-500" />;
      case "rejected":
        return <XCircle className="h-5 w-5 text-red-500" />;
      case "pending":
        return <Clock className="h-5 w-5 text-yellow-500" />;
      default:
        return <AlertCircle className="h-5 w-5 text-gray-500" />;
    }
  };

  const getStatusColor = (status: string) => {
    switch (status.toLowerCase()) {
      case "approved":
        return "bg-green-100 text-green-800";
      case "rejected":
        return "bg-red-100 text-red-800";
      case "pending":
        return "bg-yellow-100 text-yellow-800";
      default:
        return "bg-gray-100 text-gray-800";
    }
  };

  const getPriorityColor = (daysOld: number) => {
    if (daysOld > 7) return "border-l-red-500";
    if (daysOld > 3) return "border-l-yellow-500";
    return "border-l-green-500";
  };

  if (isLoading) return <Loading />;

  if (error) {
    return (
      <div className="dashboard-container">
        <div className="text-center py-8">
          <p className="text-red-500">Error loading applications</p>
        </div>
      </div>
    );
  }

  // Get unique properties for filter
  const uniqueProperties = [...new Set(applications?.map(app => ({
    id: app.property_id,
    title: app.property?.title || `Property ${app.property_id}`
  })) || [])];

  const statusCounts = {
    all: applications?.length || 0,
    pending: applications?.filter(app => app.status === "pending").length || 0,
    approved: applications?.filter(app => app.status === "approved").length || 0,
    rejected: applications?.filter(app => app.status === "rejected").length || 0,
  };

  return (
    <div className="dashboard-container bg-gray-50 min-h-screen">
      {/* Header with tabs */}
      <div className="bg-white border-b border-gray-200 px-6 py-4">
        <div className="flex items-center justify-between mb-4">
          <h1 className="text-2xl font-semibold text-gray-900">Applications</h1>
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
                placeholder="Culver City, CA"
                className="w-64 pl-10 pr-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary focus:border-transparent"
              />
            </div>
            <select
              value={statusFilter}
              onChange={(e) => setStatusFilter(e.target.value)}
              className="px-3 py-2 border border-gray-300 rounded-lg"
            >
              <option value="all">Price</option>
              <option value="pending">Pending</option>
              <option value="approved">Approved</option>
              <option value="rejected">Rejected</option>
            </select>
            <select className="px-3 py-2 border border-gray-300 rounded-lg">
              <option>Beds/Baths</option>
            </select>
            <select className="px-3 py-2 border border-gray-300 rounded-lg">
              <option>Home Type</option>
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

      {/* Applications List */}
      <div className="p-6">
        {filteredApplications.length > 0 ? (
          <div className="space-y-4">
            {/* Mock applications based on screenshot */}
            {[
              {
                id: 1,
                property: "Sunset Private Villa in Kuta Bali",
                location: "Kuta Selatan, Bali, Indonesia",
                price: "$530",
                rentedFor: "2 days",
                status: "Active Leases",
                statusColor: "bg-green-100 text-green-800",
                startDate: "08/09/2024",
                endDate: "10/09/2024", 
                nextPayment: "10/09/2024",
                renter: {
                  name: "Syarip Yunus",
                  phone: "+62 8533709677",
                  email: "syaripyunus@gmail.com",
                  avatar: "/api/placeholder/40/40"
                }
              },
              {
                id: 2,
                property: "Sunset Private Villa in Kuta Bali",
                location: "Kuta Selatan, Bali, Indonesia", 
                price: "$530",
                rentedFor: "2 days",
                status: "Rental Application",
                statusColor: "bg-orange-100 text-orange-800",
                startDate: "08/09/2024",
                endDate: "10/09/2024",
                nextPayment: "10/09/2024",
                renter: {
                  name: "Kimberly Rider",
                  phone: "+62 8533709677", 
                  email: "kimberly@gmail.com",
                  avatar: "/api/placeholder/40/40"
                }
              },
              {
                id: 3,
                property: "Sunset Private Villa in Kuta Bali",
                location: "Kuta Selatan, Bali, Indonesia",
                price: "$530", 
                rentedFor: "2 days",
                status: "Inactive Leases",
                statusColor: "bg-red-100 text-red-800",
                startDate: "08/09/2024",
                endDate: "10/09/2024",
                nextPayment: "-",
                renter: {
                  name: "John Doe",
                  phone: "+62 8533709677",
                  email: "kimberly@gmail.com", 
                  avatar: "/api/placeholder/40/40"
                }
              }
            ].map((application) => (
              <div key={application.id} className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
                <div className="flex items-start justify-between">
                  {/* Property and Details */}
                  <div className="flex gap-4">
                    <img 
                      src="/api/placeholder/120/80" 
                      alt={application.property} 
                      className="w-20 h-16 rounded-lg object-cover"
                    />
                    <div>
                      <h3 className="text-lg font-semibold text-gray-900 mb-1">{application.property}</h3>
                      <p className="text-gray-600 flex items-center gap-1 mb-2">
                        <MapPin className="h-4 w-4" />
                        {application.location}
                      </p>
                      <div className="text-2xl font-bold text-gray-900">
                        {application.price} <span className="text-sm font-normal text-gray-500">night</span>
                      </div>
                      <p className="text-sm text-gray-500">Rented for {application.rentedFor}</p>
                    </div>
                  </div>

                  {/* Status and Dates */}
                  <div className="flex flex-col items-end gap-4">
                    <div className="flex flex-col items-end gap-2">
                      <span className="text-sm text-gray-600">Status</span>
                      <span className={`px-3 py-1 rounded-lg text-sm font-medium ${application.statusColor}`}>
                        {application.status}
                      </span>
                    </div>
                    
                    <div className="grid grid-cols-3 gap-4 text-sm">
                      <div className="text-right">
                        <div className="text-gray-600">Start Date</div>
                        <div className="font-medium">{application.startDate}</div>
                      </div>
                      <div className="text-right">
                        <div className="text-gray-600">End Date</div>
                        <div className="font-medium">{application.endDate}</div>
                      </div>
                      <div className="text-right">
                        <div className="text-gray-600">Next Payment</div>
                        <div className="font-medium">{application.nextPayment}</div>
                      </div>
                    </div>
                  </div>

                  {/* Renter Details */}
                  <div className="bg-gray-50 rounded-lg p-4 min-w-[250px]">
                    <h4 className="text-sm font-medium text-gray-900 mb-3">Renters</h4>
                    <div className="flex items-center gap-3">
                      <img 
                        src={application.renter.avatar} 
                        alt={application.renter.name}
                        className="w-10 h-10 rounded-full object-cover"
                      />
                      <div className="flex-1">
                        <p className="font-medium text-gray-900">{application.renter.name}</p>
                        <div className="flex items-center gap-1 text-sm text-gray-600">
                          <Phone className="h-3 w-3" />
                          {application.renter.phone}
                        </div>
                        <div className="flex items-center gap-1 text-sm text-gray-600">
                          <Mail className="h-3 w-3" />
                          {application.renter.email}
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
                    <button className="flex items-center gap-2 px-4 py-2 bg-gray-900 text-white rounded-lg hover:bg-gray-800 transition-colors">
                      <svg className="h-4 w-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 10v6m0 0l-3-3m3 3l3-3m2 8H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
                      </svg>
                      Download Agreement
                    </button>
                    
                    {application.status === "Rental Application" && (
                      <div className="flex gap-2 mt-2">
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
                    
                    {application.status === "Inactive Leases" && (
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
                d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z"
              />
            </svg>
          </div>
          <h3 className="text-lg font-medium text-gray-900 mb-2">
            {statusFilter === "all" && propertyFilter === "all" 
              ? "No applications yet" 
              : "No applications match your filters"
            }
          </h3>
          <p className="text-gray-500">
            {statusFilter === "all" && propertyFilter === "all"
              ? "Applications will appear here once tenants start applying to your properties."
              : "Try adjusting your filter criteria to see more results."
            }
          </p>
        </div>
        )}
      </div>
    </div>
  );
};

export default ManagerApplicationsPage;