import React, { useEffect, useState, useContext } from 'react';
import { useNavigate } from 'react-router-dom';
import api from '../services/api';
import { AuthContext } from '../context/AuthContext';
import { useLanguage } from '../context/LanguageContext';

const Booking = () => {
    const { t } = useLanguage();
    const [bookings, setBookings] = useState([]);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState(null);
    const [cancelReason, setCancelReason] = useState("");
    const [cancellingId, setCancellingId] = useState(null);
    const { user } = useContext(AuthContext);
    const navigate = useNavigate();

    useEffect(() => {
        const fetchBookings = async () => {
            if (!user) {
                navigate('/login');
                return;
            }

            try {
                const response = await api.get('/bookings/');
                setBookings(response.data);
            } catch (error) {
                console.error('Failed to fetch bookings', error);
                setError(t('errorConnecting'));
            } finally {
                setLoading(false);
            }
        };

        fetchBookings();
    }, [user, navigate, t]);

    const handleCancelClick = (bookingId) => {
        setCancellingId(bookingId);
        setCancelReason("");
    };

    const submitCancellation = async () => {
        if (!cancelReason.trim()) return alert(t('provideReason'));
        try {
            await api.put(`/bookings/${cancellingId}/cancel`, { reason: cancelReason });
            alert(t('cancelSuccess'));
            setBookings(prev => prev.map(b =>
                b.id === cancellingId ? { ...b, status: 'cancelled', cancellation_reason: cancelReason } : b
            ));
            setCancellingId(null);
        } catch (err) {
            alert(t('cancelFailed', { error: err.response?.data?.detail || err.message }));
        }
    };

    if (loading) return <div className="container" style={{ padding: '2rem' }}>{t('loading')}</div>;
    if (error) return <div className="container" style={{ padding: '2rem', color: 'red' }}>{error}</div>;

    return (
        <div className="container" style={{ padding: '2rem 1rem' }}>
            <h2 className="gradient-text mb-4" style={{ fontSize: '2.5rem', fontWeight: '800' }}>{t('myBookingsTitle')}</h2>

            {bookings.length === 0 ? (
                <div className="card" style={{ textAlign: 'center', padding: '3rem' }}>
                    <p className="text-muted" style={{ fontSize: '1.2rem' }}>{t('noBookings')}</p>
                </div>
            ) : (
                <div style={{ display: 'grid', gap: '1.5rem', gridTemplateColumns: 'repeat(auto-fill, minmax(400px, 1fr))' }}>
                    {bookings.map((booking) => (
                        <div key={booking.id} className="card shadow-hover" style={{ padding: '1.5rem', borderRadius: '15px' }}>
                            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', marginBottom: '1rem' }}>
                                <h3 style={{ margin: 0, fontSize: '1.3rem', fontWeight: '700' }}>{booking.hotel_name || "Hotel"}</h3>
                                <div style={{
                                    padding: '4px 12px',
                                    borderRadius: '50px',
                                    fontSize: '0.8rem',
                                    fontWeight: '600',
                                    backgroundColor: booking.status === 'cancelled' ? 'rgba(239, 68, 68, 0.1)' : 'rgba(16, 185, 129, 0.1)',
                                    color: booking.status === 'cancelled' ? '#ef4444' : '#10b981',
                                    textTransform: 'capitalize'
                                }}>
                                    {booking.status}
                                </div>
                            </div>

                            <div style={{ display: 'flex', flexDirection: 'column', gap: '8px', color: '#4b5563', fontSize: '0.95rem' }}>
                                <div style={{ display: 'flex', justifyContent: 'space-between' }}>
                                    <span style={{ opacity: 0.7 }}>📅 {t('checkIn')}:</span>
                                    <span style={{ fontWeight: '500' }}>{new Date(booking.check_in).toLocaleDateString()}</span>
                                </div>
                                <div style={{ display: 'flex', justifyContent: 'space-between' }}>
                                    <span style={{ opacity: 0.7 }}>📅 {t('checkOut')}:</span>
                                    <span style={{ fontWeight: '500' }}>{new Date(booking.check_out).toLocaleDateString()}</span>
                                </div>
                                {booking.status === 'cancelled' && (
                                    <div style={{ marginTop: '8px', padding: '10px', backgroundColor: '#fff5f5', borderRadius: '8px', borderLeft: '3px solid #ef4444' }}>
                                        <p style={{ margin: 0, fontSize: '0.85rem', color: '#b91c1c' }}>
                                            <strong>{t('reason')}:</strong> {booking.cancellation_reason}
                                        </p>
                                    </div>
                                )}
                            </div>

                            {booking.status !== 'cancelled' && (
                                <div style={{ marginTop: '1.5rem', paddingTop: '1rem', borderTop: '1px solid #f3f4f6' }}>
                                    {cancellingId === booking.id ? (
                                        <div style={{ display: 'flex', flexDirection: 'column', gap: '10px' }}>
                                            <input
                                                type="text"
                                                placeholder={t('cancelReasonPlaceholder')}
                                                value={cancelReason}
                                                onChange={(e) => setCancelReason(e.target.value)}
                                                style={{
                                                    padding: '0.8rem',
                                                    borderRadius: '8px',
                                                    border: '1px solid #d1d5db',
                                                    width: '100%',
                                                    outline: 'none'
                                                }}
                                            />
                                            <div style={{ display: 'flex', gap: '8px' }}>
                                                <button
                                                    onClick={submitCancellation}
                                                    className="btn btn-danger"
                                                    style={{ flex: 2, padding: '0.6rem', fontWeight: '600' }}
                                                >
                                                    {t('confirm')}
                                                </button>
                                                <button
                                                    onClick={() => setCancellingId(null)}
                                                    className="btn btn-secondary"
                                                    style={{ flex: 1, padding: '0.6rem', fontWeight: '600' }}
                                                >
                                                    {t('back')}
                                                </button>
                                            </div>
                                        </div>
                                    ) : (
                                        <button
                                            onClick={() => handleCancelClick(booking.id)}
                                            style={{
                                                width: '100%',
                                                padding: '0.7rem',
                                                borderRadius: '10px',
                                                border: '1px solid #ef4444',
                                                backgroundColor: 'transparent',
                                                color: '#ef4444',
                                                fontWeight: '600',
                                                cursor: 'pointer',
                                                transition: 'all 0.2s'
                                            }}
                                            onMouseOver={(e) => e.target.style.backgroundColor = 'rgba(239, 68, 68, 0.05)'}
                                            onMouseOut={(e) => e.target.style.backgroundColor = 'transparent'}
                                        >
                                            {t('cancelBooking')}
                                        </button>
                                    )}
                                </div>
                            )}
                        </div>
                    ))}
                </div>
            )}
        </div>
    );
};

export default Booking;
