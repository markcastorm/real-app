"use client";

import { useEffect } from "react";
import { useRouter } from "next/navigation";
import { useAuth } from "./(auth)/authProvider";
import ClientNavbar from "@/components/ClientNavbar";
import Landing from "./(nondashboard)/landing/page";

export default function Home() {
  const { user, isLoading } = useAuth();
  const router = useRouter();

  // Redirect authenticated users to their appropriate dashboard
  useEffect(() => {
    if (!isLoading && user) {
      const userRole = user.userRole?.toLowerCase();
      console.log("🏠 Home page: Authenticated user detected with role:", userRole);
      
      if (userRole === "manager") {
        console.log("🏢 Redirecting manager to properties dashboard");
        router.push("/managers/properties");
      } else if (userRole === "tenant") {
        console.log("🏠 Redirecting tenant to favorites dashboard");
        router.push("/tenants/favorites");
      }
    }
  }, [user, isLoading, router]);

  // Show loading while checking authentication
  if (isLoading) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-primary"></div>
      </div>
    );
  }

  // Show landing page for unauthenticated users
  return (
    <div className="h-full w-full">
      <ClientNavbar />
      <main className={`h-full flex w-full flex-col`}>
        <Landing />
      </main>
    </div>
  );
}
