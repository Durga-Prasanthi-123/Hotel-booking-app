import React, { useState, useEffect, useContext } from 'react';
import api from '../services/api';
import { AuthContext } from '../context/AuthContext';
import { useLanguage } from '../context/LanguageContext';
import Button from '../components/ui/Button';

const Profile = () => {
    const { t } = useLanguage();
    const { user: authUser } = useContext(AuthContext);
    const [profile, setProfile] = useState(null);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState(null);
    const [isEditing, setIsEditing] = useState(false);
    const [formData, setFormData] = useState({
        username: '',
        email: ''
    });
    const [successMessage, setSuccessMessage] = useState('');

    useEffect(() => {
        const fetchProfile = async () => {
            try {
                const response = await api.get('/users/me');
                setProfile(response.data);
                setFormData({
                    username: response.data.username,
                    email: response.data.email
                });
            } catch (err) {
                console.error('Failed to fetch profile', err);
                setError(t('errorConnecting'));
            } finally {
                setLoading(false);
            }
        };

        fetchProfile();
    }, [t]);

    const handleChange = (e) => {
        setFormData({
            ...formData,
            [e.target.name]: e.target.value
        });
    };

    const handleSubmit = async (e) => {
        e.preventDefault();
        setError(null);
        setSuccessMessage('');
        try {
            const response = await api.put('/users/me', {
                username: formData.username
            });
            setProfile(response.data);
            setIsEditing(false);
            setSuccessMessage(t('profileUpdated'));
        } catch (err) {
            console.error('Failed to update profile', err);
            setError(err.response?.data?.detail || t('errorConnecting'));
        }
    };

    if (loading) return <div className="container" style={{ padding: '2rem' }}>{t('loadingProfile')}</div>;
    if (error) return <div className="container" style={{ padding: '2rem', color: 'red' }}>{error}</div>;

    return (
        <div className="container" style={{ maxWidth: '800px', margin: '2rem auto', padding: '1rem' }}>
            <div className="card shadow-hover" style={{ padding: '2.5rem', borderRadius: '20px' }}>
                <h2 className="gradient-text mb-4" style={{ fontSize: '2.5rem', fontWeight: '800' }}>{t('myProfileTitle')}</h2>

                {successMessage && (
                    <div style={{
                        color: '#065f46',
                        backgroundColor: '#d1fae5',
                        padding: '1rem',
                        borderRadius: '10px',
                        marginBottom: '1.5rem',
                        border: '1px solid #a7f3d0',
                        fontWeight: '500'
                    }}>
                        ✅ {successMessage}
                    </div>
                )}

                {!isEditing ? (
                    <div style={{ display: 'flex', flexDirection: 'column', gap: '1.5rem' }}>
                        {/* Premium Loyalty Card */}
                        <div className="glass-strong" style={{
                            padding: '2rem',
                            borderRadius: '20px',
                            background: 'linear-gradient(135deg, #1a1a2e 0%, #16213e 100%)',
                            color: 'white',
                            position: 'relative',
                            overflow: 'hidden',
                            boxShadow: '0 10px 30px rgba(0,0,0,0.3)',
                            marginBottom: '1rem'
                        }}>
                            <div style={{ position: 'absolute', top: '-10px', right: '-10px', fontSize: '10rem', opacity: 0.05, pointerEvents: 'none' }}>💎</div>
                            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start' }}>
                                <div>
                                    <h4 style={{ margin: 0, fontSize: '0.9rem', opacity: 0.7, textTransform: 'uppercase', letterSpacing: '2px' }}>{t('membershipTier') || 'Membership Tier'}</h4>
                                    <h3 className="gradient-text" style={{ margin: '5px 0 20px 0', fontSize: '2rem', fontWeight: '800' }}>DIAMOND ELITE</h3>
                                </div>
                                <div style={{ textAlign: 'right' }}>
                                    <div style={{ fontSize: '0.8rem', opacity: 0.7 }}>{t('availablePoints') || 'Available Points'}</div>
                                    <div style={{ fontSize: '1.5rem', fontWeight: '700' }}>24,500</div>
                                </div>
                            </div>
                            <div style={{ marginTop: '20px' }}>
                                <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '0.85rem', marginBottom: '8px' }}>
                                    <span>{t('progressToNextTier') || 'Progress to next tier'}</span>
                                    <span>85%</span>
                                </div>
                                <div style={{ height: '8px', background: 'rgba(255,255,255,0.1)', borderRadius: '10px', overflow: 'hidden' }}>
                                    <div style={{ width: '85%', height: '100%', background: 'linear-gradient(90deg, #667eea, #764ba2)', borderRadius: '10px' }}></div>
                                </div>
                            </div>
                        </div>

                        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(3, 1fr)', gap: '1rem', marginTop: '1rem' }}>
                            <div className="glass" style={{ padding: '1.5rem', borderRadius: '15px', textAlign: 'center' }}>
                                <div style={{ fontSize: '1.5rem', marginBottom: '5px' }}>🏨</div>
                                <div style={{ fontWeight: '700', fontSize: '1.2rem' }}>12</div>
                                <div style={{ fontSize: '0.75rem', color: '#6b7280' }}>Total Stays</div>
                            </div>
                            <div className="glass" style={{ padding: '1.5rem', borderRadius: '15px', textAlign: 'center' }}>
                                <div style={{ fontSize: '1.5rem', marginBottom: '5px' }}>📅</div>
                                <div style={{ fontWeight: '700', fontSize: '1.2rem' }}>2</div>
                                <div style={{ fontSize: '0.75rem', color: '#6b7280' }}>Upcoming</div>
                            </div>
                            <div className="glass" style={{ padding: '1.5rem', borderRadius: '15px', textAlign: 'center' }}>
                                <div style={{ fontSize: '1.5rem', marginBottom: '5px' }}>💰</div>
                                <div style={{ fontWeight: '700', fontSize: '1.2rem' }}>₹45k+</div>
                                <div style={{ fontSize: '0.75rem', color: '#6b7280' }}>Saved Total</div>
                            </div>
                        </div>

                        <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem', marginTop: '1rem' }}>
                            <div style={{ display: 'grid', gridTemplateColumns: '150px 1fr', gap: '1rem', alignItems: 'center' }}>
                                <span style={{ fontWeight: '600', color: '#6b7280' }}>{t('username')}:</span>
                                <span style={{ fontSize: '1.1rem', fontWeight: '500' }}>{profile.username}</span>
                            </div>
                            <div style={{ display: 'grid', gridTemplateColumns: '150px 1fr', gap: '1rem', alignItems: 'center' }}>
                                <span style={{ fontWeight: '600', color: '#6b7280' }}>{t('email')}:</span>
                                <span style={{ fontSize: '1.1rem', fontWeight: '500' }}>{profile.email}</span>
                            </div>
                            <div style={{ display: 'grid', gridTemplateColumns: '150px 1fr', gap: '1rem', alignItems: 'center' }}>
                                <span style={{ fontWeight: '600', color: '#6b7280' }}>{t('memberSince')}:</span>
                                <span style={{ fontSize: '1.1rem', fontWeight: '500' }}>{new Date(profile.created_at).toLocaleDateString()}</span>
                            </div>
                        </div>

                        <div style={{ marginTop: '1.5rem', display: 'flex', gap: '1rem' }}>
                            <Button
                                onClick={() => setIsEditing(true)}
                                style={{ flex: 1, padding: '0.8rem', borderRadius: '12px', fontWeight: '600' }}
                            >
                                ✏️ {t('editProfile')}
                            </Button>
                            <Button
                                onClick={() => navigate('/bookings')}
                                style={{ flex: 1, padding: '0.8rem', borderRadius: '12px', fontWeight: '600', background: 'transparent', border: '2px solid #667eea', color: '#667eea' }}
                            >
                                📋 {t('viewBookings') || 'My Bookings'}
                            </Button>
                        </div>
                    </div>
                ) : (
                    <form onSubmit={handleSubmit} style={{ display: 'flex', flexDirection: 'column', gap: '1.5rem' }}>
                        <div>
                            <label style={{ display: 'block', marginBottom: '0.5rem', fontWeight: '600', color: '#4b5563' }}>{t('username')}</label>
                            <input
                                type="text"
                                name="username"
                                value={formData.username}
                                onChange={handleChange}
                                style={{
                                    width: '100%',
                                    padding: '0.8rem',
                                    borderRadius: '10px',
                                    border: '1px solid #d1d5db',
                                    outline: 'none',
                                    fontSize: '1rem'
                                }}
                                required
                            />
                        </div>
                        <div>
                            <label style={{ display: 'block', marginBottom: '0.5rem', fontWeight: '600', color: '#4b5563' }}>{t('email')}</label>
                            <input
                                type="email"
                                name="email"
                                value={formData.email}
                                disabled
                                style={{
                                    width: '100%',
                                    padding: '0.8rem',
                                    borderRadius: '10px',
                                    border: '1px solid #e5e7eb',
                                    backgroundColor: '#f9fafb',
                                    color: '#6b7280',
                                    cursor: 'not-allowed',
                                    fontSize: '1rem'
                                }}
                            />
                            <small style={{ color: '#9ca3af', display: 'block', marginTop: '0.5rem' }}>ℹ️ {t('emailCannotChange')}</small>
                        </div>
                        <div style={{ display: 'flex', gap: '1rem', marginTop: '1rem' }}>
                            <Button type="submit" style={{ flex: 1, padding: '0.8rem', borderRadius: '12px', fontWeight: '600' }}>
                                {t('saveChanges')}
                            </Button>
                            <Button
                                type="button"
                                onClick={() => setIsEditing(false)}
                                style={{
                                    flex: 1,
                                    padding: '0.8rem',
                                    borderRadius: '12px',
                                    fontWeight: '600',
                                    backgroundColor: '#f3f4f6',
                                    color: '#374151',
                                    border: '1px solid #d1d5db'
                                }}
                            >
                                {t('cancel')}
                            </Button>
                        </div>
                    </form>
                )}
            </div>
        </div >
    );
};

export default Profile;
