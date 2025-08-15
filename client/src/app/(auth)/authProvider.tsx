"use client";

import React, { createContext, useContext, useEffect, useState } from "react";
import { useRouter, usePathname } from "next/navigation";
import { useGetAuthUserQuery } from "@/state/api";
import Cookies from "js-cookie";

interface AuthContextType {
  user: User | null;
  isLoading: boolean;
  isAuthenticated: boolean;
  logout: () => void;
}

const AuthContext = createContext<AuthContextType | undefined>(undefined);

export const useAuth = () => {
  const context = useContext(AuthContext);
  if (!context) {
    throw new Error("useAuth must be used within an AuthProvider");
  }
  return context;
};

const AuthProvider = ({ children }: { children: React.ReactNode }) => {
  const [user, setUser] = useState<User | null>(null);
  const [isLoading, setIsLoading] = useState(true);
  const [token, setToken] = useState<string | undefined>(undefined);

  // Only access cookies on client side
  useEffect(() => {
    setToken(Cookies.get("auth_token"));
  }, []);
  
  const {
    data: userData,
    isLoading: isQueryLoading,
    error,
  } = useGetAuthUserQuery(undefined, {
    skip: !token,
  });

  useEffect(() => {
    if (!token) {
      setUser(null);
      setIsLoading(false);
      return;
    }

    if (userData) {
      setUser(userData);
      setIsLoading(false);
    } else if (error) {
      setUser(null);
      setIsLoading(false);
      Cookies.remove("auth_token");
    } else {
      setIsLoading(isQueryLoading);
    }
  }, [token, userData, error, isQueryLoading]);

  const logout = () => {
    Cookies.remove("auth_token");
    setUser(null);
    window.location.href = "/";
  };

  const isAuthenticated = !!user && !!token;

  return (
    <AuthContext.Provider
      value={{
        user,
        isLoading,
        isAuthenticated,
        logout,
      }}
    >
      {children}
    </AuthContext.Provider>
  );
};

const Auth = ({ children }: { children: React.ReactNode }) => {
  const { user, isLoading } = useAuth();
  const router = useRouter();
  const pathname = usePathname();

  const isAuthPage = pathname.match(/^\/(signin|signup)$/);
  const isDashboardPage =
    pathname.startsWith("/manager") || pathname.startsWith("/tenants");

  // Redirect authenticated users away from auth pages
  useEffect(() => {
    if (!isLoading && user && isAuthPage) {
      console.log("🔄 Redirecting authenticated user away from auth page");
      const role = user.userRole;
      if (role === "tenant") {
        router.push("/tenants/favorites");
      } else if (role === "manager") {
        router.push("/managers/properties");
      } else {
        router.push("/");
      }
    }
  }, [user, isAuthPage, router, isLoading]);

  // Redirect unauthenticated users away from dashboard pages
  useEffect(() => {
    if (!isLoading && !user && isDashboardPage) {
      router.push("/signin");
    }
  }, [user, isDashboardPage, router, isLoading]);

  // Show loading spinner during auth check
  if (isLoading && (isAuthPage || isDashboardPage)) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-primary"></div>
      </div>
    );
  }

  // Allow access to public pages without authentication
  if (!isAuthPage && !isDashboardPage) {
    return <>{children}</>;
  }

  // Show auth pages for unauthenticated users
  if (isAuthPage && !user) {
    return <>{children}</>;
  }

  // Show dashboard pages for authenticated users
  if (isDashboardPage && user) {
    return <>{children}</>;
  }

  // Fallback
  return <>{children}</>;
};

export { AuthProvider };
export default Auth;