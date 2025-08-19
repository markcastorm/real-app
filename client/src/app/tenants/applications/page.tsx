"use client";

import React from "react";
import { useAuth } from "@/app/(auth)/authProvider";
import { useGetTenantApplicationsQuery } from "@/state/api";
import Loading from "@/components/Loading";
import { FileText, Calendar, MapPin, DollarSign, User, Clock, CheckCircle, XCircle, AlertCircle } from "lucide-react";

const ApplicationsPage = () => {
  const { user } = useAuth();
  
  const { data: applications, isLoading, error } = useGetTenantApplicationsQuery(
    user?.cognitoInfo?.userId || "",
    { skip: !user?.cognitoInfo?.userId }
  );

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

  if (isLoading) return <Loading />;

  if (error) {
    return (
      <div className="min-h-screen bg-gray-50">
        <div className="text-center py-8">
          <p className="text-red-500">Error loading applications</p>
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
            <div className="p-2 bg-blue-100 rounded-lg">
              <FileText className="h-6 w-6 text-blue-600" />
            </div>
            <div>
              <h1 className="text-2xl font-semibold text-gray-900">My Applications</h1>
              <p className="text-gray-600">Track your rental applications</p>
            </div>
          </div>
          {applications && applications.length > 0 && (
            <div className="text-sm text-gray-500">
              {applications.length} application{applications.length !== 1 ? 's' : ''}
            </div>
          )}
        </div>
      </div>

      {/* Content */}
      <div className="p-6">
        {applications && applications.length > 0 ? (
        <div className="space-y-6">
          {applications.map((application: any) => (
            <div
              key={application.id}
              className="bg-white rounded-lg shadow-sm border border-gray-200 p-6"
            >
              <div className="flex items-start justify-between mb-4">
                <div className="flex items-center gap-3">
                  <div className="p-2 bg-primary/10 rounded-lg">
                    <FileText className="h-6 w-6 text-primary" />
                  </div>
                  <div>
                    <h3 className="text-lg font-semibold text-gray-900">
                      {application.property?.title || "Property Application"}
                    </h3>
                    <p className="text-sm text-gray-500">
                      Application #{application.id}
                    </p>
                  </div>
                </div>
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
                    Applied: {new Date(application.created_at).toLocaleDateString()}
                  </span>
                </div>
                <div className="flex items-center gap-2 text-sm text-gray-600">
                  <User className="h-4 w-4" />
                  <span>
                    Move-in: {application.move_in_date ? new Date(application.move_in_date).toLocaleDateString() : "N/A"}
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

              {application.status === "approved" && (
                <div className="bg-green-50 border border-green-200 rounded-lg p-4">
                  <div className="flex items-center gap-2 text-green-800 mb-2">
                    <CheckCircle className="h-5 w-5" />
                    <span className="font-medium">Congratulations!</span>
                  </div>
                  <p className="text-sm text-green-700">
                    Your application has been approved. The property manager will contact you soon with next steps.
                  </p>
                </div>
              )}

              {application.status === "rejected" && (
                <div className="bg-red-50 border border-red-200 rounded-lg p-4">
                  <div className="flex items-center gap-2 text-red-800 mb-2">
                    <XCircle className="h-5 w-5" />
                    <span className="font-medium">Application Not Approved</span>
                  </div>
                  <p className="text-sm text-red-700">
                    Unfortunately, your application was not approved. You can apply for other properties.
                  </p>
                </div>
              )}

              <div className="flex items-center justify-between pt-4 border-t border-gray-200">
                <div className="text-xs text-gray-500">
                  Last updated: {new Date(application.updated_at).toLocaleDateString()}
                </div>
                <div className="flex gap-2">
                  <button
                    className="px-4 py-2 text-sm text-primary border border-primary rounded-lg hover:bg-primary hover:text-white transition-colors"
                    onClick={() => window.open(`/properties/${application.property?.id}`, "_blank")}
                  >
                    View Property
                  </button>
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
            No applications yet
          </h3>
          <p className="text-gray-500 mb-6">
            Start browsing properties and submit your first application.
          </p>
          <a
            href="/tenants/residences"
            className="inline-flex items-center px-4 py-2 border border-transparent text-sm font-medium rounded-lg shadow-sm text-white bg-gray-900 hover:bg-gray-800 transition-colors"
          >
            Browse Properties
          </a>
        </div>
        )}
      </div>
    </div>
  );
};

export default ApplicationsPage;