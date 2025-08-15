"use client";

import React, { useState } from "react";
import { useRouter } from "next/navigation";
import LoginForm from "@/components/auth/LoginForm";
import { useLoginMutation } from "@/state/api";

const SignInPage = () => {
  const [error, setError] = useState<string>("");
  const [login, { isLoading }] = useLoginMutation();
  const router = useRouter();

  const handleLogin = async (data: { email: string; password: string }) => {
    try {
      console.log("🚀 Starting login with data:", data);
      setError("");
      
      const result = await login(data).unwrap();
      console.log("✅ Login successful:", result);
      
      // Follow original pattern: redirect to home, let layout handle role-based routing
      console.log("✅ Login successful, redirecting to home");
      console.log("👤 User role:", result.user.role);
      
      // Add small delay to ensure token is set
      await new Promise(resolve => setTimeout(resolve, 100));
      
      // Redirect to home page - layout will handle role-based routing
      router.push("/");
      console.log("🔄 Redirect to home triggered");
    } catch (err: unknown) {
      console.error("❌ Login failed:", err);
      const error = err as { data?: { message?: string } };
      setError(error?.data?.message || "Login failed. Please try again.");
    }
  };

  return (
    <LoginForm
      onSubmit={handleLogin}
      isLoading={isLoading}
      error={error}
    />
  );
};

export default SignInPage;