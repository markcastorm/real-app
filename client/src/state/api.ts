import { createApi, fetchBaseQuery } from "@reduxjs/toolkit/query/react";
import { fetchAuthSession, getCurrentUser } from "aws-amplify/auth";

export const api = createApi({
  baseQuery: fetchBaseQuery({
    baseUrl: process.env.NEXT_PUBLIC_API_BASE_URL,
  }),
  reducerPath: "api",
  tagTypes: [],
  endpoints: (build) => ({
    getAuthUser: build.query<User, void>({
      queryFn: async(_N_E_STYLE_LOAD, _queryApi, _extraoptions, fetchwithBQ) => {
        try {
          const session=await fetchAuthSession();
          const { idToken } = session.tokens ?? {};
          const user = await getCurrentUser();
          const USERRole = idToken?.payload["custom:role"] as string;

        } catch (error) {

        }

      }
    })
  }),
});

export const {} = api;
