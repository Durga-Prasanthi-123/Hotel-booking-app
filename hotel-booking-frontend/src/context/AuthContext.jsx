import React, { createContext, useState, useEffect } from 'react';
import { login as loginService, register as registerService } from '../services/auth';

export const AuthContext = createContext();

export const AuthProvider = ({ children }) => {
    const [user, setUser] = useState(null);
    const [loading, setLoading] = useState(true);

    useEffect(() => {
        const token = localStorage.getItem('token');
        if (token) {
            // Ideally, validate token with backend here
            setUser({ token }); // Placeholder
        }
        setLoading(false);
    }, []);

    const login = async (email, password) => {
        const data = await loginService(email, password);
        localStorage.setItem('token', data.access_token);
        setUser({ token: data.access_token });
    };

    const register = async (username, email, password) => {
        await registerService(username, email, password);
    };

    const logout = () => {
        localStorage.removeItem('token');
        setUser(null);
    };

    return (
        <AuthContext.Provider value={{ user, login, register, logout, loading }}>
            {children}
        </AuthContext.Provider>
    );
};
