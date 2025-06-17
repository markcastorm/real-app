"use client";

import React from 'react';
import { Amplify } from 'aws-amplify';
import { Authenticator, Heading, useAuthenticator, View } from '@aws-amplify/ui-react';
import { signUp } from 'aws-amplify/auth';
import '@aws-amplify/ui-react/styles.css';



Amplify.configure({
  Auth: {
    Cognito: {
      userPoolId: process.env.NEXT_PUBLIC_AWS_COGNITO_USER_POOL_ID!,
      userPoolClientId:
        process.env.NEXT_PUBLIC_AWS_COGNITO_USER_POOL_CLIENT_ID!,
    },
  },
});

const components = {
    Header() {
        return (
            <View className='mt-6 mb-7'>
                <Heading level={3} className='!text-2xl !font-bold' >
                    RENT
                    <span className='text-secondary-500 font-light hover:!text-primary-300'>
                        FINLEY
                    </span>
                </Heading>
                <p className="text-muted-foreground mt-2">
                    <span className='font-bold'>Welcome!</span>Kindly signIn to continue
                </p>

            </View>
        )
    },

};

const formFields = {
    signIn: {
        username: {
            placeholder: "Enter your email",
            label: "Email",
            isRequired: true

        },
        password: {
            placeholder: "Enter your password",
            label: "Email",
            isRequired: true

        },
    },
    signUp: {
        username: {
            order:1,
            placeholder: "Choose a username",
            label: "Email",
            isRequired: true

        },
        email: {
            order: 2,
            placeholder: "Enter your email address",
            label: "Email",
            isRequired: true

        },
        password: {
            order:3,
            placeholder: "Create a password",
            label: "Password",
            isRequired: true

        },
        confirm_password: {
            order:3,
            placeholder: "Confirm your password",
            label: "Confirm Password",
            isRequired: true

        },
    }

}

const Auth = ({ children }: {children: React.ReactNode}) => {
    const isPublicRoute = typeof window !== 'undefined' && 
        (window.location.pathname === '/' || window.location.pathname.startsWith('/public'));
    
    if (isPublicRoute) {
        return <div className='h-full'>{children}</div>;
    }
    
    return (
        <div className='h-full'>
            <Authenticator
                components={components}
                formFields={formFields}
            >
                {() => <>{children}</>}
            </Authenticator>
        </div>
    );
}

export default Auth;