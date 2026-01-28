import React, { useContext } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { AuthContext } from '../context/AuthContext';

const Navbar = () => {
    const { user, logout } = useContext(AuthContext);
    const navigate = useNavigate();

    const handleLogout = () => {
        logout();
        navigate('/login');
    };

    return (
        <nav style={{ background: '#333', color: '#fff', padding: '1rem' }}>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', maxWidth: '1200px', margin: '0 auto' }}>
                <Link to="/" style={{ color: '#fff', textDecoration: 'none', fontSize: '1.5rem', fontWeight: 'bold' }}>HotelBooking</Link>
                <div>
                    <Link to="/" style={{ color: '#fff', textDecoration: 'none', marginRight: '1rem' }}>Home</Link>
                    <Link to="/hotels" style={{ color: '#fff', textDecoration: 'none', marginRight: '1rem' }}>Hotels</Link>
                    {user ? (
                        <>
                            <Link to="/bookings" style={{ color: '#fff', textDecoration: 'none', marginRight: '1rem' }}>My Bookings</Link>
                            <Link to="/profile" style={{ color: '#fff', textDecoration: 'none', marginRight: '1rem' }}>My Profile</Link>
                            <button onClick={handleLogout} style={{ background: 'transparent', border: '1px solid #fff', color: '#fff', padding: '0.5rem', cursor: 'pointer' }}>Logout</button>
                        </>
                    ) : (
                        <>
                            <Link to="/login" style={{ color: '#fff', textDecoration: 'none', marginRight: '1rem' }}>Login</Link>
                            <Link to="/register" style={{ background: '#007bff', color: '#fff', padding: '0.5rem 1rem', borderRadius: '4px', textDecoration: 'none' }}>Register</Link>
                        </>
                    )}
                </div>
            </div>
        </nav>
    );
};

export default Navbar;
