import React, { useContext } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { AuthContext } from '../context/AuthContext';
import { useLanguage } from '../context/LanguageContext';

const Navbar = ({ onVoiceClick }) => {
    const { user, logout } = useContext(AuthContext);
    const { language, setLanguage, t } = useLanguage();
    const navigate = useNavigate();

    const handleLogout = () => {
        logout();
        navigate('/login');
    };

    return (
        <nav className="glass" style={{
            color: '#fff',
            padding: '1rem 2rem',
            position: 'sticky',
            top: 0,
            zIndex: 100,
            background: 'rgba(26, 26, 46, 0.8)'
        }}>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', maxWidth: '1400px', margin: '0 auto' }}>
                <div style={{ display: 'flex', alignItems: 'center', gap: '2rem' }}>
                    <Link to="/" style={{ color: '#fff', textDecoration: 'none', fontSize: '1.8rem', fontWeight: '800', letterSpacing: '-1px' }} className="gradient-text">
                        LUXE<span style={{ color: '#fff', fontSize: '1.5rem', fontWeight: '300' }}>Stay</span>
                    </Link>
                    <div style={{ display: 'flex', gap: '1.5rem' }}>
                        <Link to="/" style={{ color: 'rgba(255,255,255,0.8)', textDecoration: 'none', fontWeight: '500' }}>{t('home')}</Link>
                        <Link to="/hotels" style={{ color: 'rgba(255,255,255,0.8)', textDecoration: 'none', fontWeight: '500' }}>{t('hotels')}</Link>
                    </div>
                </div>

                <div style={{ display: 'flex', alignItems: 'center', gap: '1.5rem' }}>
                    {/* Language Selector */}
                    <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
                        <span style={{ fontSize: '0.9rem', color: 'rgba(255,255,255,0.6)' }}>🌐</span>
                        <select
                            value={language}
                            onChange={(e) => setLanguage(e.target.value)}
                            style={{
                                background: 'rgba(255,255,255,0.1)',
                                border: '1px solid rgba(255,255,255,0.2)',
                                color: 'white',
                                borderRadius: '4px',
                                padding: '2px 5px',
                                cursor: 'pointer',
                                outline: 'none',
                                fontSize: '0.85rem'
                            }}
                        >
                            <option value="en" style={{ color: 'black' }}>English</option>
                            <option value="hi" style={{ color: 'black' }}>Hindi</option>
                            <option value="te" style={{ color: 'black' }}>Telugu</option>
                            <option value="ta" style={{ color: 'black' }}>Tamil</option>
                            <option value="kn" style={{ color: 'black' }}>Kannada</option>
                        </select>
                    </div>

                    <button
                        onClick={onVoiceClick}
                        style={{
                            background: 'linear-gradient(135deg, #00d2ff 0%, #3a7bd5 100%)',
                            border: 'none',
                            color: 'white',
                            padding: '0.6rem 1.2rem',
                            borderRadius: '50px',
                            cursor: 'pointer',
                            display: 'flex',
                            alignItems: 'center',
                            gap: '8px',
                            fontWeight: '600',
                            boxShadow: '0 4px 15px rgba(0, 210, 255, 0.3)'
                        }}
                    >
                        <span>🎤</span> {t('voiceAi')}
                    </button>

                    {user ? (
                        <>
                            <Link to="/bookings" style={{ color: 'rgba(255,255,255,0.8)', textDecoration: 'none' }}>{t('myBookings')}</Link>
                            <Link to="/profile" style={{ color: 'rgba(255,255,255,0.8)', textDecoration: 'none' }}>{t('profile')}</Link>
                            <button onClick={handleLogout} className="btn-outline" style={{ color: 'white', borderColor: 'rgba(255,255,255,0.3)', padding: '0.5rem 1.2rem' }}>{t('logout')}</button>
                        </>
                    ) : (
                        <>
                            <Link to="/login" style={{ color: 'rgba(255,255,255,0.8)', textDecoration: 'none' }}>{t('login')}</Link>
                            <Link to="/register" className="btn-primary" style={{ padding: '0.6rem 1.5rem' }}>{t('register')}</Link>
                        </>
                    )}
                </div>
            </div>
        </nav>
    );
};

export default Navbar;
