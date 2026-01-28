import React, { useEffect, useState, useContext } from 'react';
import { useNavigate } from 'react-router-dom';
import api from '../services/api';
import { AuthContext } from '../context/AuthContext';

const Booking = () => {
    const [bookings, setBookings] = useState([]);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState(null);
    const { user } = useContext(AuthContext);
    const navigate = useNavigate();

    useEffect(() => {
        const fetchBookings = async () => {
            // Check if user is logged in
            if (!user) {
                console.log('No user found, redirecting to login');
                navigate('/login');
                return;
            }

            try {
                const token = localStorage.getItem('token');
                console.log('Token exists:', !!token);
                console.log('Token value:', token ? token.substring(0, 20) + '...' : 'null');
                const response = await api.get('/bookings/');
                console.log('Bookings response:', response.data);
                setBookings(response.data);
            } catch (error) {
                console.error('Failed to fetch bookings', error);
                console.error('Error response:', error.response);
                setError(`Failed to load bookings: ${error.response?.data?.detail || error.message}`);
            } finally {
                setLoading(false);
            }
        };

        fetchBookings();
    }, [user, navigate]);

    if (loading) return <div>Loading...</div>;
    if (error) return <div style={{ color: 'red' }}>{error}</div>;

    return (
        <div>
            <h2>My Bookings</h2>
            {bookings.length === 0 ? (
                <p>No bookings found.</p>
            ) : (
                <div style={{ display: 'grid', gap: '1rem' }}>
                    {bookings.map((booking) => (
                        <div key={booking.id} className="card">
                            <h3>{booking.hotel_name}</h3>
                            <p><strong>Status:</strong> {booking.status}</p>
                            <p><strong>Check-in:</strong> {new Date(booking.check_in).toLocaleDateString()}</p>
                            <p><strong>Check-out:</strong> {new Date(booking.check_out).toLocaleDateString()}</p>
                        </div>
                    ))}
                </div>
            )}
        </div>
    );
};

export default Booking;
