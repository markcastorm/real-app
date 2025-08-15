"use client";

import React from "react";
import { useAuth } from "@/app/(auth)/authProvider";
import { SidebarProvider, SidebarInset, SidebarTrigger } from "@/components/ui/sidebar";
import AppSidebar from "@/components/AppSidebar";
import Loading from "@/components/Loading";
import { Bell, Search, User } from "lucide-react";

export default function ManagerLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  const { user, isLoading, logout } = useAuth();

  if (isLoading) {
    return <Loading />;
  }

  // Redirect to signin if not authenticated (handled by Auth wrapper)
  if (!user) {
    return null;
  }

  // Redirect if user is not a manager
  if (user.userRole !== "manager") {
    window.location.href = user.userRole === "tenant" ? "/tenants/favorites" : "/";
    return null;
  }

  return (
    <SidebarProvider>
      <AppSidebar userType="manager" />
      <SidebarInset>
        {/* Dashboard Header */}
        <header className="sticky top-0 flex h-16 shrink-0 items-center gap-2 border-b bg-background px-4">
          <SidebarTrigger className="-ml-1" />
          <div className="flex-1" />
          <div className="flex items-center gap-3">
            <button className="p-2 hover:bg-gray-100 rounded-lg">
              <Search className="h-4 w-4" />
            </button>
            <button className="p-2 hover:bg-gray-100 rounded-lg">
              <Bell className="h-4 w-4" />
            </button>
            <div className="flex items-center gap-2">
              <div className="w-8 h-8 bg-primary rounded-full flex items-center justify-center">
                <User className="h-4 w-4 text-white" />
              </div>
              <div className="hidden sm:block">
                <p className="text-sm font-medium">{user.cognitoInfo.username}</p>
                <p className="text-xs text-gray-500">Manager</p>
              </div>
              <button
                onClick={logout}
                className="ml-2 px-3 py-1 text-xs text-gray-600 hover:text-gray-900"
              >
                Logout
              </button>
            </div>
          </div>
        </header>
        {children}
      </SidebarInset>
    </SidebarProvider>
  );
}