"use client";

import React, { useState, useRef, useEffect } from "react";
import { User, Settings, LayoutDashboard, LogOut, ChevronDown } from "lucide-react";
import { useAuth } from "@/app/(auth)/authProvider";
import { useRouter } from "next/navigation";

const UserProfileDropdown = () => {
  const [isOpen, setIsOpen] = useState(false);
  const dropdownRef = useRef<HTMLDivElement>(null);
  const { user, logout } = useAuth();
  const router = useRouter();

  // Close dropdown when clicking outside
  useEffect(() => {
    const handleClickOutside = (event: MouseEvent) => {
      if (dropdownRef.current && !dropdownRef.current.contains(event.target as Node)) {
        setIsOpen(false);
      }
    };

    document.addEventListener("mousedown", handleClickOutside);
    return () => document.removeEventListener("mousedown", handleClickOutside);
  }, []);

  const handleDashboard = () => {
    const userRole = user?.userRole?.toLowerCase();
    if (userRole === "manager") {
      router.push("/managers/properties");
    } else if (userRole === "tenant") {
      router.push("/tenants/favorites");
    }
    setIsOpen(false);
  };

  const handleSettings = () => {
    const userRole = user?.userRole?.toLowerCase();
    if (userRole === "manager") {
      router.push("/managers/settings");
    } else if (userRole === "tenant") {
      router.push("/tenants/settings");
    }
    setIsOpen(false);
  };

  const handleLogout = () => {
    logout();
    setIsOpen(false);
  };

  if (!user) return null;

  return (
    <div className="relative" ref={dropdownRef}>
      {/* Profile Button */}
      <button
        onClick={() => setIsOpen(!isOpen)}
        className="flex items-center gap-2 px-3 py-2 rounded-lg hover:bg-white/10 transition-colors duration-200"
      >
        {/* Profile Picture */}
        <div className="w-8 h-8 bg-secondary-500 rounded-full flex items-center justify-center text-white font-medium">
          <User className="h-4 w-4" />
        </div>
        
        {/* Username (hidden on mobile) */}
        <span className="text-white font-medium hidden sm:block">
          {user.userInfo.username}
        </span>
        
        {/* Chevron Icon */}
        <ChevronDown 
          className={`h-4 w-4 text-white transition-transform duration-200 ${
            isOpen ? "rotate-180" : ""
          }`} 
        />
      </button>

      {/* Dropdown Menu */}
      {isOpen && (
        <div className="absolute right-0 mt-2 w-64 bg-white rounded-lg shadow-lg border border-gray-200 py-2 z-50">
          {/* User Info Header */}
          <div className="px-4 py-3 border-b border-gray-100">
            <div className="flex items-center gap-3">
              <div className="w-10 h-10 bg-secondary-500 rounded-full flex items-center justify-center text-white font-medium">
                <User className="h-5 w-5" />
              </div>
              <div>
                <p className="font-medium text-gray-900">{user.userInfo.username}</p>
                <p className="text-sm text-gray-500">{user.userInfo.email}</p>
                <p className="text-xs text-primary-600 capitalize font-medium">
                  {user.userRole}
                </p>
              </div>
            </div>
          </div>

          {/* Menu Items */}
          <div className="py-1">
            <button
              onClick={handleDashboard}
              className="w-full flex items-center gap-3 px-4 py-2 text-gray-700 hover:bg-gray-50 transition-colors"
            >
              <LayoutDashboard className="h-4 w-4 text-gray-500" />
              <span>My Dashboard</span>
            </button>

            <button
              onClick={handleSettings}
              className="w-full flex items-center gap-3 px-4 py-2 text-gray-700 hover:bg-gray-50 transition-colors"
            >
              <Settings className="h-4 w-4 text-gray-500" />
              <span>Account Settings</span>
            </button>
          </div>

          {/* Logout Section */}
          <div className="border-t border-gray-100 py-1">
            <button
              onClick={handleLogout}
              className="w-full flex items-center gap-3 px-4 py-2 text-red-600 hover:bg-red-50 transition-colors"
            >
              <LogOut className="h-4 w-4" />
              <span>Logout</span>
            </button>
          </div>
        </div>
      )}
    </div>
  );
};

export default UserProfileDropdown;