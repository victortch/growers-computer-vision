"use client"

import { createContext, useState, useEffect } from 'react';
import { getAuth } from './auth_repository';

export interface UserContextType {
    first_name: string;
    last_name: string;
    display_name: string;
    email: string;
    picture: string;
}


interface AuthContextType {
    auth: UserContextType | null;
    setAuth: React.Dispatch<React.SetStateAction<UserContextType | null>>;
}

const defaultAuthValues: AuthContextType = {
    auth: null,
    setAuth: () => {} // Empty function for initialization
};

export const AuthContext = createContext<AuthContextType>(defaultAuthValues);

export function AuthProvider({ children }: { children: any }) {
    const [auth, setAuth] = useState<UserContextType | null>(null);

    useEffect(() => {
        const reloadAuth = () => {
            getAuth().then((result) => setAuth(result)).catch((error) => setAuth(null))
        }

        reloadAuth();
    },[])

    const value: AuthContextType = {auth, setAuth}
    return (
        <AuthContext.Provider value={value}>
            {children}
        </AuthContext.Provider>
    );
}
