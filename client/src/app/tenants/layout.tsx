"use client";

import React from "react";
import { useAuth } from "@/app/(auth)/authProvider";
import { SidebarProvider, SidebarInset } from "@/components/ui/sidebar";
import AppSidebar from "@/components/AppSidebar";
import Loading from "@/components/Loading";
import DashboardHeader from "@/components/DashboardHeader";

export default function TenantLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  const { user, isLoading } = useAuth();

  if (isLoading) {
    return <Loading />;
  }

  // Redirect to signin if not authenticated (handled by Auth wrapper)
  if (!user) {
    return null;
  }

  // Redirect if user is not a tenant
  if (user.userRole !== "tenant") {
    window.location.href = user.userRole === "manager" ? "/managers/properties" : "/";
    return null;
  }

  const handleSearchClick = () => {
    // Handle search functionality for tenants
    console.log("Search clicked in tenant dashboard");
    // Could open a search modal or navigate to search page
  };

  return (
    <div className="h-screen flex flex-col">
      {/* Header - Full Width */}
      <DashboardHeader onSearchClick={handleSearchClick} />
      
      {/* Main Content Area */}
      <div className="flex-1 flex overflow-hidden">
        <SidebarProvider>
          <AppSidebar userType="tenant" />
          <SidebarInset className="flex-1">
            {/* Content Area */}
            <main className="h-full overflow-auto">
              {children}
            </main>
          </SidebarInset>
        </SidebarProvider>
      </div>
    </div>
  );
}