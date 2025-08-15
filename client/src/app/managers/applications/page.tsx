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
  Mail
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
    <div className="dashboard-container">
      <Header name="Property Applications" />
      
      {/* Stats Cards */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-6 mt-6 mb-6">
        <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm font-medium text-gray-600">Total Applications</p>
              <p className="text-2xl font-bold text-gray-900">{statusCounts.all}</p>
            </div>
            <div className="p-3 bg-blue-100 rounded-lg">
              <FileText className="h-6 w-6 text-blue-600" />
            </div>
          </div>
        </div>

        <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm font-medium text-gray-600">Pending Review</p>
              <p className="text-2xl font-bold text-yellow-600">{statusCounts.pending}</p>
            </div>
            <div className="p-3 bg-yellow-100 rounded-lg">
              <Clock className="h-6 w-6 text-yellow-600" />
            </div>
          </div>
        </div>

        <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm font-medium text-gray-600">Approved</p>
              <p className="text-2xl font-bold text-green-600">{statusCounts.approved}</p>
            </div>
            <div className="p-3 bg-green-100 rounded-lg">
              <CheckCircle className="h-6 w-6 text-green-600" />
            </div>
          </div>
        </div>

        <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm font-medium text-gray-600">Rejected</p>
              <p className="text-2xl font-bold text-red-600">{statusCounts.rejected}</p>
            </div>
            <div className="p-3 bg-red-100 rounded-lg">
              <XCircle className="h-6 w-6 text-red-600" />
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
          
          <select
            value={statusFilter}
            onChange={(e) => setStatusFilter(e.target.value)}
            className="px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary focus:border-transparent"
          >
            <option value="all">All Status</option>
            <option value="pending">Pending</option>
            <option value="approved">Approved</option>
            <option value="rejected">Rejected</option>
          </select>

          <select
            value={propertyFilter}
            onChange={(e) => setPropertyFilter(e.target.value)}
            className="px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary focus:border-transparent"
          >
            <option value="all">All Properties</option>
            {uniqueProperties.map(property => (
              <option key={property.id} value={property.id.toString()}>
                {property.title}
              </option>
            ))}
          </select>

          <div className="ml-auto text-sm text-gray-600">
            {filteredApplications.length} applications
          </div>
        </div>
      </div>

      {/* Applications List */}
      {filteredApplications.length > 0 ? (
        <div className="space-y-6">
          {filteredApplications.map((application: any) => {
            const daysOld = Math.floor(
              (new Date().getTime() - new Date(application.created_at).getTime()) / (1000 * 60 * 60 * 24)
            );

            return (
              <div
                key={application.id}
                className={`bg-white rounded-lg shadow-sm border-l-4 ${getPriorityColor(daysOld)} border-r border-t border-b border-gray-200 p-6`}
              >
                <div className="flex items-start justify-between mb-4">
                  <div className="flex items-center gap-3">
                    <div className="p-2 bg-primary/10 rounded-lg">
                      <User className="h-6 w-6 text-primary" />
                    </div>
                    <div>
                      <h3 className="text-lg font-semibold text-gray-900">
                        {application.tenant?.user?.username || "Unknown Applicant"}
                      </h3>
                      <p className="text-sm text-gray-500">
                        Application #{application.id} • {application.property?.title}
                      </p>
                    </div>
                  </div>
                  <div className="flex items-center gap-3">
                    <div className="flex items-center gap-2">
                      {getStatusIcon(application.status)}
                      <span
                        className={`px-3 py-1 rounded-full text-xs font-medium ${getStatusColor(
                          application.status
                        )}`}
                      >
                        {application.status}
                      </span>
                    </div>
                    <div className="text-xs text-gray-500">
                      {daysOld} days ago
                    </div>
                  </div>
                </div>

                <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4 mb-4">
                  <div className="flex items-center gap-2 text-sm text-gray-600">
                    <MapPin className="h-4 w-4" />
                    <span>{application.property?.location?.address || "N/A"}</span>
                  </div>
                  <div className="flex items-center gap-2 text-sm text-gray-600">
                    <DollarSign className="h-4 w-4" />
                    <span>${application.property?.rent_amount || "N/A"}/month</span>
                  </div>
                  <div className="flex items-center gap-2 text-sm text-gray-600">
                    <Calendar className="h-4 w-4" />
                    <span>
                      Move-in: {application.move_in_date ? new Date(application.move_in_date).toLocaleDateString() : "Flexible"}
                    </span>
                  </div>
                  <div className="flex items-center gap-2 text-sm text-gray-600">
                    <Calendar className="h-4 w-4" />
                    <span>
                      Applied: {new Date(application.created_at).toLocaleDateString()}
                    </span>
                  </div>
                </div>

                {application.message && (
                  <div className="bg-gray-50 rounded-lg p-4 mb-4">
                    <p className="text-sm text-gray-700">
                      <strong>Application Message:</strong> {application.message}
                    </p>
                  </div>
                )}

                {/* Tenant Contact Info */}
                <div className="bg-blue-50 rounded-lg p-4 mb-4">
                  <h4 className="text-sm font-medium text-gray-900 mb-2">Contact Information</h4>
                  <div className="grid grid-cols-1 md:grid-cols-2 gap-2 text-sm text-gray-600">
                    <div className="flex items-center gap-2">
                      <Mail className="h-4 w-4" />
                      <span>{application.tenant?.user?.email || "Not provided"}</span>
                    </div>
                    <div className="flex items-center gap-2">
                      <Phone className="h-4 w-4" />
                      <span>{application.tenant?.phone || "Not provided"}</span>
                    </div>
                  </div>
                </div>

                {/* Action Buttons */}
                <div className="flex items-center justify-between pt-4 border-t border-gray-200">
                  <div className="text-xs text-gray-500">
                    Last updated: {new Date(application.updated_at).toLocaleDateString()}
                  </div>
                  
                  {application.status === "pending" && (
                    <div className="flex gap-2">
                      <button
                        onClick={() => handleStatusUpdate(application.id, "rejected")}
                        className="px-4 py-2 text-sm text-red-600 border border-red-300 rounded-lg hover:bg-red-50 transition-colors"
                      >
                        Reject
                      </button>
                      <button
                        onClick={() => handleStatusUpdate(application.id, "approved")}
                        className="px-4 py-2 text-sm text-white bg-green-600 rounded-lg hover:bg-green-700 transition-colors"
                      >
                        Approve
                      </button>
                    </div>
                  )}
                  
                  {application.status !== "pending" && (
                    <div className="flex gap-2">
                      <button
                        className="px-4 py-2 text-sm text-primary border border-primary rounded-lg hover:bg-primary hover:text-white transition-colors"
                        onClick={() => window.open(`/properties/${application.property?.id}`, "_blank")}
                      >
                        <Eye className="inline h-4 w-4 mr-1" />
                        View Property
                      </button>
                      
                      {application.status !== "pending" && (
                        <button
                          onClick={() => handleStatusUpdate(application.id, "pending")}
                          className="px-4 py-2 text-sm text-gray-600 border border-gray-300 rounded-lg hover:bg-gray-50 transition-colors"
                        >
                          Reset to Pending
                        </button>
                      )}
                    </div>
                  )}
                </div>
              </div>
            );
          })}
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
  );
};

export default ManagerApplicationsPage;