import React from "react";
import { usePathname } from "next/navigation";
import Link from "next/link";
import {
  Sidebar,
  SidebarContent,
  SidebarGroup,
  SidebarGroupContent,
  SidebarGroupLabel,
  SidebarMenu,
  SidebarMenuButton,
  SidebarMenuItem,
  SidebarHeader,
} from "@/components/ui/sidebar";
import {
  Home,
  Heart,
  FileText,
  Settings,
  Building,
  Plus,
  Users,
  BarChart3,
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
      icon: BarChart3,
    },
    {
      title: "Payment Methods",
      url: "/managers/payments",
      icon: Settings,
    },
    {
      title: "Settings",
      url: "/managers/settings",
      icon: Settings,
    },
  ];

  const items = userType === "tenant" ? tenantItems : managerItems;

  return (
    <Sidebar>
      <SidebarHeader>
        <div className="flex items-center gap-2 px-2 py-2">
          <div className="h-8 w-8 bg-primary rounded-lg flex items-center justify-center">
            <Home className="h-5 w-5 text-white" />
          </div>
          <div className="flex flex-col">
            <span className="text-sm font-semibold">RealEstate</span>
            <span className="text-xs text-gray-500 capitalize">{userType}</span>
          </div>
        </div>
      </SidebarHeader>
      
      <SidebarContent>
        <SidebarGroup>
          <SidebarGroupLabel>
            {userType === "tenant" ? "Tenant Dashboard" : "Manager Dashboard"}
          </SidebarGroupLabel>
          <SidebarGroupContent>
            <SidebarMenu>
              {items.map((item) => (
                <SidebarMenuItem key={item.title}>
                  <SidebarMenuButton asChild isActive={pathname === item.url}>
                    <Link href={item.url}>
                      <item.icon size={20} />
                      <span>{item.title}</span>
                    </Link>
                  </SidebarMenuButton>
                </SidebarMenuItem>
              ))}
            </SidebarMenu>
          </SidebarGroupContent>
        </SidebarGroup>
      </SidebarContent>
    </Sidebar>
  );
};

export default AppSidebar;