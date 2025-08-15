"use client";

import React, { useState } from "react";
import { useRouter } from "next/navigation";
import SignupForm from "@/components/auth/SignupForm";
import { useSignupMutation } from "@/state/api";

const SignUpPage = () => {
  const [error, setError] = useState<string>("");
  const [signup, { isLoading }] = useSignupMutation();
  const router = useRouter();

  const handleSignup = async (data: {
    username: string;
    email: string;
    password: string;
    role: "tenant" | "manager";
  }) => {
    try {
      console.log("🚀 Starting signup with data:", data);
      setError("");
      
      const result = await signup(data).unwrap();
      console.log("✅ Signup successful:", result);
      
      // Follow original pattern: redirect to home, let layout handle role-based routing
      console.log("✅ Signup successful, redirecting to home");
      console.log("👤 User role:", result.user.role);
      
      // Add small delay to ensure token is set
      await new Promise(resolve => setTimeout(resolve, 100));
      
      // Redirect to home page - layout will handle role-based routing
      router.push("/");
      console.log("🔄 Redirect to home triggered");
    } catch (err: unknown) {
      console.error("❌ Signup failed:", err);
      const error = err as { data?: { message?: string } };
      setError(error?.data?.message || "Signup failed. Please try again.");
    }
  };

  return (
    <SignupForm
      onSubmit={handleSignup}
      isLoading={isLoading}
      error={error}
    />
  );
};

export default SignUpPage;