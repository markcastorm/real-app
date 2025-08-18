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
        <header className="sticky top-0 flex h-16 shrink-0 items-center gap-2 border-b bg-gray-900 text-white px-4">
          <SidebarTrigger className="-ml-1 text-white hover:bg-gray-800" />
          
          {/* BASECLUB Logo */}
          <div className="flex items-center gap-3">
            <h1 className="text-lg font-bold text-white">BASE<span className="text-gray-300">CLUB</span></h1>
            <button className="flex items-center gap-2 px-3 py-2 bg-gray-800 text-white rounded-lg hover:bg-gray-700 transition-colors">
              <Search className="h-4 w-4" />
              Search Rentals
            </button>
          </div>
          
          <div className="flex-1" />
          
          <div className="flex items-center gap-3">
            <button className="p-2 hover:bg-gray-800 rounded-lg relative">
              <Bell className="h-4 w-4" />
              <span className="absolute -top-1 -right-1 h-3 w-3 bg-red-500 rounded-full"></span>
            </button>
            <button className="p-2 hover:bg-gray-800 rounded-lg relative">
              <Search className="h-4 w-4" />
              <span className="absolute -top-1 -right-1 h-3 w-3 bg-red-500 rounded-full"></span>
            </button>
            <div className="flex items-center gap-2">
              <div className="w-8 h-8 bg-gray-600 rounded-full flex items-center justify-center">
                <User className="h-4 w-4 text-white" />
              </div>
              <div className="hidden sm:block">
                <p className="text-sm font-medium text-white">{user.cognitoInfo.username}</p>
                <p className="text-xs text-gray-300">Manager</p>
              </div>
              <button
                onClick={logout}
                className="ml-2 px-3 py-1 text-xs text-gray-300 hover:text-white"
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