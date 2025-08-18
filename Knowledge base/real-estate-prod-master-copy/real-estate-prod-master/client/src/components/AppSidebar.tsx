import React from "react";
import { usePathname } from "next/navigation";
import Link from "next/link";
import {
  Sidebar,
  SidebarContent,
  SidebarGroup,
  SidebarGroupContent,
  SidebarMenu,
  SidebarMenuButton,
  SidebarMenuItem,
  SidebarHeader,
  SidebarFooter,
} from "@/components/ui/sidebar";
import {
  Home,
  Heart,
  FileText,
  Settings,
  Building,
  Users,
  DollarSign,
  CreditCard,
  BarChart3,
  Grid3X3,
  List,
} from "lucide-react";

interface AppSidebarProps {
  userType: "manager" | "tenant";
}

const AppSidebar: React.FC<AppSidebarProps> = ({ userType }) => {
  const pathname = usePathname();

  const tenantItems = [
    {
      title: "Favorites",
      url: "/tenants/favorites",
      icon: Heart,
    },
    {
      title: "Browse Properties",
      url: "/tenants/residences",
      icon: Home,
    },
    {
      title: "My Applications",
      url: "/tenants/applications",
      icon: FileText,
    },
    {
      title: "Settings",
      url: "/tenants/settings",
      icon: Settings,
    },
  ];

  const managerItems = [
    {
      title: "Properties",
      url: "/managers/properties",
      icon: Building,
    },
    {
      title: "Applications",
      url: "/managers/applications",
      icon: FileText,
    },
    {
      title: "Tenants",
      url: "/managers/tenants",
      icon: Users,
    },
    {
      title: "Billing History",
      url: "/managers/billing",
      icon: DollarSign,
    },
    {
      title: "Payment Methods",
      url: "/managers/payments",
      icon: CreditCard,
    },
    {
      title: "Settings",
      url: "/managers/settings",
      icon: Settings,
    },
  ];

  const items = userType === "tenant" ? tenantItems : managerItems;

  return (
    <Sidebar className="border-r border-gray-200">
      {/* Header with Logo */}
      <SidebarHeader className="border-b border-gray-200 px-6 py-4">
        <Link href="/" className="flex items-center gap-3">
          <div className="h-8 w-8 bg-gray-900 rounded-lg flex items-center justify-center">
            <span className="text-white font-bold text-sm">BC</span>
          </div>
          <div className="flex flex-col">
            <span className="text-lg font-bold text-gray-900">BASECLUB</span>
          </div>
        </Link>
      </SidebarHeader>
      
      {/* Main Navigation */}
      <SidebarContent className="px-3 py-4">
        <SidebarGroup>
          <SidebarGroupContent>
            <SidebarMenu className="space-y-1">
              {items.map((item) => {
                const isActive = pathname === item.url;
                return (
                  <SidebarMenuItem key={item.title}>
                    <SidebarMenuButton 
                      asChild 
                      size="lg"
                      className={`
                        w-full justify-start px-3 py-3 rounded-lg text-gray-700 hover:bg-gray-100 hover:text-gray-900 transition-all duration-200
                        ${isActive 
                          ? 'bg-gray-900 text-white hover:bg-gray-800 hover:text-white shadow-sm' 
                          : ''
                        }
                      `}
                    >
                      <Link href={item.url} className="flex items-center gap-3 w-full">
                        <item.icon 
                          size={20} 
                          className={`
                            ${isActive ? 'text-white' : 'text-gray-500'}
                          `}
                        />
                        <span className="font-medium text-sm">{item.title}</span>
                      </Link>
                    </SidebarMenuButton>
                  </SidebarMenuItem>
                );
              })}
            </SidebarMenu>
          </SidebarGroupContent>
        </SidebarGroup>
      </SidebarContent>

      {/* Footer - Optional user info or additional actions */}
      <SidebarFooter className="border-t border-gray-200 p-4">
        <div className="text-xs text-gray-500 text-center">
          {userType === "manager" ? "Manager Dashboard" : "Tenant Portal"}
        </div>
      </SidebarFooter>
    </Sidebar>
  );
};

export default AppSidebar;