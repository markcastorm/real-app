import React, { useState } from "react";
import { useAuth } from "@/app/(auth)/authProvider";
import SearchModal from "@/components/SearchModal";
import { 
  Search, 
  Bell, 
  User, 
  ChevronDown, 
  MessageSquare,
  MoreHorizontal 
} from "lucide-react";

interface DashboardHeaderProps {
  onSearch?: (filters: any) => void;
}

const DashboardHeader: React.FC<DashboardHeaderProps> = ({ onSearch }) => {
  const { user, logout } = useAuth();
  const [showUserDropdown, setShowUserDropdown] = useState(false);
  const [showSearchModal, setShowSearchModal] = useState(false);

  const handleSearchClick = () => {
    setShowSearchModal(true);
  };

  const handleSearch = (filters: any) => {
    if (onSearch) {
      onSearch(filters);
    }
    // You can also redirect to search results page here
    console.log("Search filters:", filters);
  };

  return (
    <header className="sticky top-0 z-50 w-full bg-gray-900 border-b border-gray-800">
      <div className="flex h-16 items-center justify-between px-6">
        {/* Left Section - Logo and Search */}
        <div className="flex items-center gap-4">
          {/* Logo */}
          <div className="flex items-center gap-3">
            <span className="text-white text-xl font-bold">BASECLUB</span>
          </div>

          {/* Search Button */}
          <button
            onClick={handleSearchClick}
            className="flex items-center gap-2 px-4 py-2 bg-gray-800 hover:bg-gray-700 text-white rounded-lg border border-gray-700 transition-colors duration-200 min-w-[200px]"
          >
            <Search className="h-4 w-4 text-gray-400" />
            <span className="text-gray-400 text-sm">Search Rentals</span>
          </button>
        </div>

        {/* Right Section - Notifications and User */}
        <div className="flex items-center gap-3">
          {/* Messages Icon */}
          <button className="relative p-2 text-gray-400 hover:text-white hover:bg-gray-800 rounded-lg transition-colors duration-200">
            <MessageSquare className="h-5 w-5" />
            {/* Optional notification badge */}
            <span className="absolute -top-1 -right-1 h-4 w-4 bg-red-500 text-white text-xs rounded-full flex items-center justify-center">
              2
            </span>
          </button>

          {/* Notifications Icon */}
          <button className="relative p-2 text-gray-400 hover:text-white hover:bg-gray-800 rounded-lg transition-colors duration-200">
            <Bell className="h-5 w-5" />
            {/* Optional notification badge */}
            <span className="absolute -top-1 -right-1 h-4 w-4 bg-red-500 text-white text-xs rounded-full flex items-center justify-center">
              3
            </span>
          </button>

          {/* User Profile Dropdown */}
          <div className="relative">
            <button
              onClick={() => setShowUserDropdown(!showUserDropdown)}
              className="flex items-center gap-3 px-3 py-2 text-white hover:bg-gray-800 rounded-lg transition-colors duration-200"
            >
              {/* User Avatar */}
              <div className="w-8 h-8 bg-gray-600 rounded-full flex items-center justify-center overflow-hidden">
                {user?.profilePicture ? (
                  <img 
                    src={user.profilePicture} 
                    alt="Profile" 
                    className="w-full h-full object-cover"
                  />
                ) : (
                  <User className="h-4 w-4 text-gray-300" />
                )}
              </div>

              {/* User Info */}
              <div className="hidden sm:flex flex-col items-start">
                <span className="text-sm font-medium text-white">
                  {user?.cognitoInfo?.username || user?.username || "User"}
                </span>
                <span className="text-xs text-gray-400 capitalize">
                  {user?.userRole || "Manager"}
                </span>
              </div>

              {/* Dropdown Arrow */}
              <ChevronDown className="h-4 w-4 text-gray-400" />
            </button>

            {/* Dropdown Menu */}
            {showUserDropdown && (
              <div className="absolute right-0 top-full mt-2 w-48 bg-white rounded-lg shadow-lg border border-gray-200 py-2 z-50">
                <div className="px-4 py-2 border-b border-gray-100">
                  <p className="text-sm font-medium text-gray-900">
                    {user?.cognitoInfo?.username || user?.username}
                  </p>
                  <p className="text-xs text-gray-500 capitalize">
                    {user?.userRole} Account
                  </p>
                </div>
                
                <button
                  onClick={() => {
                    // Navigate to profile/settings
                    setShowUserDropdown(false);
                  }}
                  className="w-full text-left px-4 py-2 text-sm text-gray-700 hover:bg-gray-50 transition-colors"
                >
                  Profile Settings
                </button>
                
                <button
                  onClick={() => {
                    // Navigate to account settings
                    setShowUserDropdown(false);
                  }}
                  className="w-full text-left px-4 py-2 text-sm text-gray-700 hover:bg-gray-50 transition-colors"
                >
                  Account Settings
                </button>
                
                <div className="border-t border-gray-100 mt-2 pt-2">
                  <button
                    onClick={() => {
                      logout();
                      setShowUserDropdown(false);
                    }}
                    className="w-full text-left px-4 py-2 text-sm text-red-600 hover:bg-red-50 transition-colors"
                  >
                    Sign Out
                  </button>
                </div>
              </div>
            )}
          </div>

          {/* More Options */}
          <button className="p-2 text-gray-400 hover:text-white hover:bg-gray-800 rounded-lg transition-colors duration-200">
            <MoreHorizontal className="h-5 w-5" />
          </button>
        </div>
      </div>

      {/* Click outside to close dropdown */}
      {showUserDropdown && (
        <div 
          className="fixed inset-0 z-40" 
          onClick={() => setShowUserDropdown(false)}
        />
      )}
    </header>
  );
};

export default DashboardHeader;