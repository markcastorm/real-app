import { createApi, fetchBaseQuery } from "@reduxjs/toolkit/query/react";
import Cookies from "js-cookie";

interface LoginRequest {
  email: string;
  password: string;
}

interface SignupRequest {
  username: string;
  email: string;
  password: string;
  role: "tenant" | "manager";
}

interface AuthResponse {
  access_token: string;
  user: {
    id: number;
    username: string;
    email: string;
    role: string;
    is_active: boolean;
    email_verified: boolean;
    created_at: string;
    updated_at: string;
  };
}

export const api = createApi({
  baseQuery: fetchBaseQuery({
    baseUrl: process.env.NEXT_PUBLIC_API_BASE_URL || "http://127.0.0.1:5000",
    prepareHeaders: (headers) => {
      const token = Cookies.get("auth_token");
      if (token) {
        headers.set("Authorization", `Bearer ${token}`);
      }
      return headers;
    },
  }),
  reducerPath: "api",
  tagTypes: ["User", "Properties", "Applications", "Tenants", "Managers"],
  endpoints: (build) => ({
    login: build.mutation<AuthResponse, LoginRequest>({
      query: (credentials) => ({
        url: "/login",
        method: "POST",
        body: credentials,
      }),
      transformResponse: (response: AuthResponse) => {
        if (response.access_token) {
          Cookies.set("auth_token", response.access_token, { expires: 1 });
        }
        return response;
      },
    }),
    signup: build.mutation<AuthResponse, SignupRequest>({
      query: (userData) => ({
        url: "/signup",
        method: "POST",
        body: userData,
      }),
      transformResponse: (response: AuthResponse) => {
        console.log("🍪 Setting auth token from signup response:", response);
        if (response.access_token) {
          Cookies.set("auth_token", response.access_token, { expires: 1 });
          console.log("✅ Auth token set in cookies");
        } else {
          console.log("❌ No access token in response");
        }
        return response;
      },
    }),
    logout: build.mutation<{ message: string }, void>({
      query: () => ({
        url: "/logout",
        method: "POST",
      }),
      transformResponse: (response: { message: string }) => {
        Cookies.remove("auth_token");
        return response;
      },
    }),
    getAuthUser: build.query<User, void>({
      query: () => "/me",
      providesTags: ["User"],
      transformResponse: (response: { user: Record<string, unknown> }) => {
        const user = response.user;
        return {
          cognitoInfo: {
            userId: (user.id as number).toString(),
            username: user.username as string,
          },
          userInfo: user as User["userInfo"],
          userRole: user.role as string,
        };
      },
    }),
    // Properties
    getProperties: build.query<{properties: any[], total: number, pages: number, current_page: number, per_page: number, has_next: boolean, has_prev: boolean}, any>({
      query: (params = {}) => {
        const searchParams = new URLSearchParams();
        Object.entries(params).forEach(([key, value]) => {
          if (value !== undefined && value !== null) {
            if (Array.isArray(value)) {
              searchParams.append(key, value.join(','));
            } else {
              searchParams.append(key, value.toString());
            }
          }
        });
        return `/properties?${searchParams.toString()}`;
      },
      providesTags: ["Properties"],
    }),
    getPropertyById: build.query<any, number>({
      query: (id) => `/properties/${id}`,
      providesTags: ["Properties"],
    }),
    getManagerProperties: build.query<any[], string>({
      query: (managerId) => `/managers/${managerId}/properties`,
      providesTags: ["Properties"],
    }),
    getTenantFavorites: build.query<any[], void>({
      query: () => `/tenants/favorites`,
      providesTags: ["Properties"],
    }),
    toggleFavorite: build.mutation<any, { propertyId: number }>({
      query: (data) => ({
        url: "/favorites/toggle",
        method: "POST",
        body: { property_id: data.propertyId },
      }),
      invalidatesTags: ["Properties"],
    }),
    // Applications
    createApplication: build.mutation<any, any>({
      query: (data) => ({
        url: "/applications",
        method: "POST",
        body: data,
      }),
      invalidatesTags: ["Applications"],
    }),
    getApplications: build.query<any[], any>({
      query: (params = {}) => {
        const searchParams = new URLSearchParams();
        Object.entries(params).forEach(([key, value]) => {
          if (value !== undefined && value !== null) {
            searchParams.append(key, value.toString());
          }
        });
        return `/applications?${searchParams.toString()}`;
      },
      providesTags: ["Applications"],
    }),
    getTenantApplications: build.query<any[], string>({
      query: (tenantId) => `/tenants/${tenantId}/applications`,
      providesTags: ["Applications"],
    }),
    getManagerApplications: build.query<any[], string>({
      query: (managerId) => `/managers/${managerId}/applications`,
      providesTags: ["Applications"],
    }),
    updateApplicationStatus: build.mutation<any, { id: number; status: string }>({
      query: ({ id, status }) => ({
        url: `/applications/${id}/status`,
        method: "PUT",
        body: { status },
      }),
      invalidatesTags: ["Applications"],
    }),
    // Tenants
    getTenant: build.query<any, string>({
      query: (userId) => `/tenants/user/${userId}`,
      providesTags: ["Tenants"],
    }),
    createTenant: build.mutation<any, any>({
      query: (data) => ({
        url: "/tenants",
        method: "POST",
        body: data,
      }),
      invalidatesTags: ["Tenants"],
    }),
    // Managers
    getManager: build.query<any, string>({
      query: (userId) => `/managers/user/${userId}`,
      providesTags: ["Managers"],
    }),
    createManager: build.mutation<any, any>({
      query: (data) => ({
        url: "/managers",
        method: "POST",
        body: data,
      }),
      invalidatesTags: ["Managers"],
    }),
    // Images
    uploadPropertyImages: build.mutation<any, { propertyId: number; formData: FormData }>({
      query: ({ propertyId, formData }) => ({
        url: `/properties/${propertyId}/images/upload`,
        method: "POST",
        body: formData,
      }),
      invalidatesTags: ["Properties"],
    }),
    deletePropertyImage: build.mutation<any, { propertyId: number; imageUrl: string }>({
      query: (data) => ({
        url: "/properties/images/delete",
        method: "DELETE",
        body: { property_id: data.propertyId, image_url: data.imageUrl },
      }),
      invalidatesTags: ["Properties"],
    }),
    reorderPropertyImages: build.mutation<any, { propertyId: number; imageOrder: string[] }>({
      query: (data) => ({
        url: "/properties/images/reorder",
        method: "PUT",
        body: { property_id: data.propertyId, image_order: data.imageOrder },
      }),
      invalidatesTags: ["Properties"],
    }),
    getPropertyImages: build.query<any, number>({
      query: (propertyId) => `/properties/${propertyId}/images`,
      providesTags: ["Properties"],
    }),
  }),
});

export const {
  useLoginMutation,
  useSignupMutation,
  useLogoutMutation,
  useGetAuthUserQuery,
  // Properties
  useGetPropertiesQuery,
  useGetPropertyByIdQuery,
  useGetManagerPropertiesQuery,
  useGetTenantFavoritesQuery,
  useToggleFavoriteMutation,
  // Applications
  useCreateApplicationMutation,
  useGetApplicationsQuery,
  useGetTenantApplicationsQuery,
  useGetManagerApplicationsQuery,
  useUpdateApplicationStatusMutation,
  // Tenants & Managers
  useGetTenantQuery,
  useCreateTenantMutation,
  useGetManagerQuery,
  useCreateManagerMutation,
  // Images
  useUploadPropertyImagesMutation,
  useDeletePropertyImageMutation,
  useReorderPropertyImagesMutation,
  useGetPropertyImagesQuery,
} = api;

// Alias for convenience
export const useGetPropertyQuery = useGetPropertyByIdQuery;
