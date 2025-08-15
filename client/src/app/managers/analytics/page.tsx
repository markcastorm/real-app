"use client";

import React from "react";
import { useAuth } from "@/app/(auth)/authProvider";
import { useGetManagerPropertiesQuery, useGetManagerApplicationsQuery } from "@/state/api";
import Header from "@/components/Header";
import Loading from "@/components/Loading";
import { 
  BarChart3, 
  DollarSign, 
  Building, 
  Users, 
  TrendingUp, 
  Calendar,
  Eye,
  Heart,
  FileText,
  Clock
} from "lucide-react";

const AnalyticsPage = () => {
  const { user } = useAuth();
  
  const { data: properties, isLoading: propertiesLoading } = useGetManagerPropertiesQuery(
    user?.cognitoInfo?.userId || "",
    { skip: !user?.cognitoInfo?.userId }
  );

  const { data: applications, isLoading: applicationsLoading } = useGetManagerApplicationsQuery(
    user?.cognitoInfo?.userId || "",
    { skip: !user?.cognitoInfo?.userId }
  );

  if (propertiesLoading || applicationsLoading) return <Loading />;

  // Calculate analytics
  const totalProperties = properties?.length || 0;
  const availableProperties = properties?.filter(p => p.availability_status === "available").length || 0;
  const rentedProperties = properties?.filter(p => p.availability_status === "rented").length || 0;
  const occupancyRate = totalProperties > 0 ? Math.round((rentedProperties / totalProperties) * 100) : 0;

  const totalApplications = applications?.length || 0;
  const pendingApplications = applications?.filter(a => a.status === "pending").length || 0;
  const approvedApplications = applications?.filter(a => a.status === "approved").length || 0;
  const rejectedApplications = applications?.filter(a => a.status === "rejected").length || 0;

  const totalRevenue = properties?.reduce((sum, p) => sum + (p.rent_amount || 0), 0) || 0;
  const averageRent = totalProperties > 0 ? Math.round(totalRevenue / totalProperties) : 0;
  const monthlyRevenue = rentedProperties * averageRent;

  // Recent activity (last 30 days)
  const thirtyDaysAgo = new Date();
  thirtyDaysAgo.setDate(thirtyDaysAgo.getDate() - 30);
  
  const recentApplications = applications?.filter(a => 
    new Date(a.created_at) >= thirtyDaysAgo
  ).length || 0;

  // Property type distribution
  const propertyTypeStats = properties?.reduce((acc: any, property) => {
    const type = property.property_type || "unknown";
    acc[type] = (acc[type] || 0) + 1;
    return acc;
  }, {}) || {};

  // Application trends (last 6 months)
  const getMonthlyApplications = () => {
    const months = [];
    for (let i = 5; i >= 0; i--) {
      const date = new Date();
      date.setMonth(date.getMonth() - i);
      const monthStart = new Date(date.getFullYear(), date.getMonth(), 1);
      const monthEnd = new Date(date.getFullYear(), date.getMonth() + 1, 0);
      
      const count = applications?.filter(a => {
        const appDate = new Date(a.created_at);
        return appDate >= monthStart && appDate <= monthEnd;
      }).length || 0;

      months.push({
        month: date.toLocaleDateString('en-US', { month: 'short' }),
        count
      });
    }
    return months;
  };

  const monthlyApplications = getMonthlyApplications();

  return (
    <div className="dashboard-container">
      <Header name="Analytics Dashboard" />
      
      {/* Key Metrics */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mt-6 mb-8">
        <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm font-medium text-gray-600">Total Properties</p>
              <p className="text-2xl font-bold text-gray-900">{totalProperties}</p>
              <p className="text-xs text-gray-500 mt-1">
                {availableProperties} available • {rentedProperties} rented
              </p>
            </div>
            <div className="p-3 bg-blue-100 rounded-lg">
              <Building className="h-6 w-6 text-blue-600" />
            </div>
          </div>
        </div>

        <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm font-medium text-gray-600">Occupancy Rate</p>
              <p className="text-2xl font-bold text-gray-900">{occupancyRate}%</p>
              <p className="text-xs text-green-600 mt-1 flex items-center">
                <TrendingUp className="h-3 w-3 mr-1" />
                {occupancyRate > 75 ? "Excellent" : occupancyRate > 50 ? "Good" : "Needs improvement"}
              </p>
            </div>
            <div className="p-3 bg-green-100 rounded-lg">
              <Users className="h-6 w-6 text-green-600" />
            </div>
          </div>
        </div>

        <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm font-medium text-gray-600">Monthly Revenue</p>
              <p className="text-2xl font-bold text-gray-900">${monthlyRevenue.toLocaleString()}</p>
              <p className="text-xs text-gray-500 mt-1">
                Avg: ${averageRent}/property
              </p>
            </div>
            <div className="p-3 bg-purple-100 rounded-lg">
              <DollarSign className="h-6 w-6 text-purple-600" />
            </div>
          </div>
        </div>

        <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm font-medium text-gray-600">Total Applications</p>
              <p className="text-2xl font-bold text-gray-900">{totalApplications}</p>
              <p className="text-xs text-gray-500 mt-1">
                {recentApplications} in last 30 days
              </p>
            </div>
            <div className="p-3 bg-orange-100 rounded-lg">
              <FileText className="h-6 w-6 text-orange-600" />
            </div>
          </div>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-8 mb-8">
        {/* Application Status Breakdown */}
        <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
          <div className="flex items-center gap-3 mb-6">
            <div className="p-2 bg-primary/10 rounded-lg">
              <BarChart3 className="h-6 w-6 text-primary" />
            </div>
            <h2 className="text-lg font-semibold text-gray-900">Application Status</h2>
          </div>

          <div className="space-y-4">
            <div className="flex items-center justify-between">
              <div className="flex items-center gap-3">
                <div className="w-3 h-3 bg-yellow-500 rounded-full"></div>
                <span className="text-sm text-gray-700">Pending Review</span>
              </div>
              <div className="flex items-center gap-2">
                <span className="text-sm font-medium text-gray-900">{pendingApplications}</span>
                <div className="w-24 bg-gray-200 rounded-full h-2">
                  <div
                    className="bg-yellow-500 h-2 rounded-full"
                    style={{ width: `${totalApplications > 0 ? (pendingApplications / totalApplications) * 100 : 0}%` }}
                  ></div>
                </div>
              </div>
            </div>

            <div className="flex items-center justify-between">
              <div className="flex items-center gap-3">
                <div className="w-3 h-3 bg-green-500 rounded-full"></div>
                <span className="text-sm text-gray-700">Approved</span>
              </div>
              <div className="flex items-center gap-2">
                <span className="text-sm font-medium text-gray-900">{approvedApplications}</span>
                <div className="w-24 bg-gray-200 rounded-full h-2">
                  <div
                    className="bg-green-500 h-2 rounded-full"
                    style={{ width: `${totalApplications > 0 ? (approvedApplications / totalApplications) * 100 : 0}%` }}
                  ></div>
                </div>
              </div>
            </div>

            <div className="flex items-center justify-between">
              <div className="flex items-center gap-3">
                <div className="w-3 h-3 bg-red-500 rounded-full"></div>
                <span className="text-sm text-gray-700">Rejected</span>
              </div>
              <div className="flex items-center gap-2">
                <span className="text-sm font-medium text-gray-900">{rejectedApplications}</span>
                <div className="w-24 bg-gray-200 rounded-full h-2">
                  <div
                    className="bg-red-500 h-2 rounded-full"
                    style={{ width: `${totalApplications > 0 ? (rejectedApplications / totalApplications) * 100 : 0}%` }}
                  ></div>
                </div>
              </div>
            </div>
          </div>

          {totalApplications > 0 && (
            <div className="mt-4 pt-4 border-t border-gray-200">
              <p className="text-xs text-gray-500">
                Approval rate: {Math.round((approvedApplications / totalApplications) * 100)}%
              </p>
            </div>
          )}
        </div>

        {/* Property Type Distribution */}
        <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
          <div className="flex items-center gap-3 mb-6">
            <div className="p-2 bg-primary/10 rounded-lg">
              <Building className="h-6 w-6 text-primary" />
            </div>
            <h2 className="text-lg font-semibold text-gray-900">Property Types</h2>
          </div>

          <div className="space-y-3">
            {Object.entries(propertyTypeStats).map(([type, count]: [string, any]) => (
              <div key={type} className="flex items-center justify-between">
                <span className="text-sm text-gray-700 capitalize">{type}</span>
                <div className="flex items-center gap-2">
                  <span className="text-sm font-medium text-gray-900">{count}</span>
                  <div className="w-16 bg-gray-200 rounded-full h-2">
                    <div
                      className="bg-primary h-2 rounded-full"
                      style={{ width: `${totalProperties > 0 ? (count / totalProperties) * 100 : 0}%` }}
                    ></div>
                  </div>
                </div>
              </div>
            ))}
          </div>

          {totalProperties === 0 && (
            <div className="text-center py-4">
              <p className="text-sm text-gray-500">No properties added yet</p>
            </div>
          )}
        </div>
      </div>

      {/* Application Trends */}
      <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6 mb-8">
        <div className="flex items-center gap-3 mb-6">
          <div className="p-2 bg-primary/10 rounded-lg">
            <TrendingUp className="h-6 w-6 text-primary" />
          </div>
          <h2 className="text-lg font-semibold text-gray-900">Application Trends (Last 6 Months)</h2>
        </div>

        <div className="grid grid-cols-6 gap-4">
          {monthlyApplications.map((month, index) => (
            <div key={index} className="text-center">
              <div className="mb-2">
                <div
                  className="bg-primary rounded-t"
                  style={{
                    height: `${Math.max(month.count * 10, 8)}px`,
                    minHeight: '8px',
                  }}
                ></div>
              </div>
              <p className="text-xs text-gray-600">{month.month}</p>
              <p className="text-sm font-medium text-gray-900">{month.count}</p>
            </div>
          ))}
        </div>
      </div>

      {/* Quick Actions */}
      <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
        <h2 className="text-lg font-semibold text-gray-900 mb-4">Quick Actions</h2>
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          <a
            href="/managers/properties"
            className="flex items-center gap-3 p-4 border border-gray-200 rounded-lg hover:bg-gray-50 transition-colors"
          >
            <Building className="h-6 w-6 text-primary" />
            <div>
              <h3 className="font-medium text-gray-900">Manage Properties</h3>
              <p className="text-sm text-gray-500">View and edit your properties</p>
            </div>
          </a>

          <a
            href="/managers/applications"
            className="flex items-center gap-3 p-4 border border-gray-200 rounded-lg hover:bg-gray-50 transition-colors"
          >
            <FileText className="h-6 w-6 text-primary" />
            <div>
              <h3 className="font-medium text-gray-900">Review Applications</h3>
              <p className="text-sm text-gray-500">
                {pendingApplications} pending review
              </p>
            </div>
          </a>

          <a
            href="/managers/newproperty"
            className="flex items-center gap-3 p-4 border border-gray-200 rounded-lg hover:bg-gray-50 transition-colors"
          >
            <Building className="h-6 w-6 text-primary" />
            <div>
              <h3 className="font-medium text-gray-900">Add Property</h3>
              <p className="text-sm text-gray-500">List a new rental property</p>
            </div>
          </a>
        </div>
      </div>
    </div>
  );
};

export default AnalyticsPage;