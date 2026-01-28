import React, { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { useLanguage } from '../context/LanguageContext';
import './Home.css';

const Home = () => {
    const navigate = useNavigate();
    const { t } = useLanguage();
    const [searchData, setSearchData] = useState({
        location: '',
        checkIn: '',
        checkOut: '',
        guests: 1
    });

    const handleSearchChange = (e) => {
        setSearchData({
            ...searchData,
            [e.target.name]: e.target.value
        });
    };

    const handleSearch = (e) => {
        e.preventDefault();
        // Navigate to hotels page with search params
        navigate('/hotels', { state: searchData });
    };

    const features = [
        {
            icon: '💰',
            title: t('bestPrices'),
            description: 'Find the best deals on hotels worldwide'
        },
        {
            icon: '✓',
            title: t('verifiedHotels'),
            description: 'All hotels are verified and trusted'
        },
        {
            icon: '24/7',
            title: t('support'),
            description: 'Round-the-clock customer assistance'
        },
        {
            icon: '⚡',
            title: t('easyBooking'),
            description: t('easyBooking')
        }
    ];

    const destinations = [
        {
            name: 'Hyderabad',
            image: 'destination_hyderabad_1765617719531.png',
            hotels: '150+ Hotels'
        },
        {
            name: 'Mumbai',
            image: 'destination_mumbai_1765617738262.png',
            hotels: '200+ Hotels'
        },
        {
            name: 'Goa',
            image: 'destination_goa_1765617755491.png',
            hotels: '120+ Hotels'
        }
    ];

    return (
        <div className="home-page">
            {/* Hero Section */}
            <section className="hero-section">
                <div className="hero-background"></div>

                {/* Floating Elements for Premium Feel */}
                <div className="floating-elements">
                    <div className="floating-card glass animate-float" style={{ top: '20%', left: '10%' }}>
                        <span style={{ fontSize: '1.5rem' }}>✨</span>
                        <div>
                            <div style={{ fontSize: '0.8rem', fontWeight: 'bold' }}>LUXURY</div>
                            <div style={{ fontSize: '0.6rem', opacity: 0.7 }}>5-STAR STAYS</div>
                        </div>
                    </div>
                    <div className="floating-card glass animate-float" style={{ bottom: '30%', right: '10%', animationDelay: '1s' }}>
                        <span style={{ fontSize: '1.5rem' }}>🎯</span>
                        <div>
                            <div style={{ fontSize: '0.8rem', fontWeight: 'bold' }}>BEST DEALS</div>
                            <div style={{ fontSize: '0.6rem', opacity: 0.7 }}>SAVE UP TO 40%</div>
                        </div>
                    </div>
                </div>

                <div className="hero-overlay"></div>
                <div className="hero-content">
                    <div className="container">
                        <h1 className="hero-title animate-fade-in-up">
                            {t('heroTitle').split(' ').map((word, i) =>
                                word.toLowerCase() === 'stay' || word === 'బసను' || word === 'जगह' || word === 'తంగుமிடத்தைக்' || word === 'ವಾಸ್ತವ್ಯವನ್ನು' ?
                                    <span key={i} className="gradient-text">{word} </span> : word + ' '
                            )}
                        </h1>
                        <p className="hero-subtitle animate-fade-in-up" style={{ animationDelay: '0.2s' }}>
                            {t('heroSubtitle')}
                        </p>

                        {/* Search Bar */}
                        <form onSubmit={handleSearch} className="search-container glass-strong animate-fade-in-up" style={{ animationDelay: '0.4s' }}>
                            <div className="search-grid">
                                <div className="search-field">
                                    <label htmlFor="location">📍 {t('location')}</label>
                                    <input
                                        type="text"
                                        id="location"
                                        name="location"
                                        placeholder="Where are you going?"
                                        value={searchData.location}
                                        onChange={handleSearchChange}
                                        className="search-input"
                                    />
                                </div>
                                <div className="search-field">
                                    <label htmlFor="checkIn">📅 {t('checkIn')}</label>
                                    <input
                                        type="date"
                                        id="checkIn"
                                        name="checkIn"
                                        value={searchData.checkIn}
                                        onChange={handleSearchChange}
                                        className="search-input"
                                    />
                                </div>
                                <div className="search-field">
                                    <label htmlFor="checkOut">📅 {t('checkOut')}</label>
                                    <input
                                        type="date"
                                        id="checkOut"
                                        name="checkOut"
                                        value={searchData.checkOut}
                                        onChange={handleSearchChange}
                                        className="search-input"
                                    />
                                </div>
                                <div className="search-field">
                                    <label htmlFor="guests">👥 {t('guests')}</label>
                                    <input
                                        type="number"
                                        id="guests"
                                        name="guests"
                                        min="1"
                                        max="10"
                                        value={searchData.guests}
                                        onChange={handleSearchChange}
                                        className="search-input"
                                    />
                                </div>
                            </div>
                            <button type="submit" className="btn btn-primary search-btn">
                                {t('searchHotels')}
                            </button>
                        </form>
                    </div>
                </div>
            </section>

            {/* Features Section */}
            <section className="features-section">
                <div className="container">
                    <h2 className="section-title text-center mb-5">{t('whyChooseUs')}</h2>
                    <div className="features-grid">
                        {features.map((feature, index) => (
                            <div key={index} className="feature-card card" style={{ animationDelay: `${index * 0.1}s` }}>
                                <div className="feature-icon">{feature.icon}</div>
                                <h3 className="feature-title">{feature.title}</h3>
                                <p className="feature-description text-muted">{feature.description}</p>
                            </div>
                        ))}
                    </div>
                </div>
            </section>

            {/* Live Stats Counter Section */}
            <section className="stats-section glass-strong">
                <div className="container">
                    <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(200px, 1fr))', gap: '2rem', textAlign: 'center' }}>
                        <div>
                            <div style={{ fontSize: '2.5rem', fontWeight: '800', color: '#10b981' }}>1.2M+</div>
                            <div style={{ fontSize: '1rem', color: '#6b7280', fontWeight: '500' }}>Active Users</div>
                        </div>
                        <div>
                            <div style={{ fontSize: '2.5rem', fontWeight: '800', color: '#6366f1' }}>50k+</div>
                            <div style={{ fontSize: '1rem', color: '#6b7280', fontWeight: '500' }}>Hotels Worldwide</div>
                        </div>
                        <div>
                            <div style={{ fontSize: '2.5rem', fontWeight: '800', color: '#f59e0b' }}>4.9/5</div>
                            <div style={{ fontSize: '1rem', color: '#6b7280', fontWeight: '500' }}>Average Rating</div>
                        </div>
                        <div>
                            <div style={{ fontSize: '2.5rem', fontWeight: '800', color: '#ec4899' }}>24/7</div>
                            <div style={{ fontSize: '1rem', color: '#6b7280', fontWeight: '500' }}>Fast Support</div>
                        </div>
                    </div>
                </div>
            </section>

            {/* Popular Destinations */}
            <section className="destinations-section">
                <div className="container">
                    <h2 className="section-title text-center mb-4">{t('popularDestinations')}</h2>
                    <p className="section-subtitle text-center text-muted mb-5">
                        {t('exploreDestinations')}
                    </p>
                    <div className="destinations-grid">
                        {destinations.map((destination, index) => (
                            <Link
                                key={index}
                                to="/hotels"
                                state={{ location: destination.name }}
                                className="destination-card"
                                style={{ animationDelay: `${index * 0.15}s` }}
                            >
                                <div className="destination-image-wrapper">
                                    <img
                                        src={`/brain/${destination.image}`}
                                        alt={destination.name}
                                        className="destination-image"
                                        onError={(e) => {
                                            e.target.style.display = 'none';
                                        }}
                                    />
                                    <div className="destination-overlay"></div>
                                </div>
                                <div className="destination-info">
                                    <h3 className="destination-name">{destination.name}</h3>
                                    <p className="destination-hotels text-muted">{destination.hotels}</p>
                                </div>
                            </Link>
                        ))}
                    </div>
                </div>
            </section>

            {/* CTA Section */}
            <section className="cta-section">
                <div className="container text-center">
                    <h2 className="cta-title mb-3">{t('readyJourney')}</h2>
                    <p className="cta-subtitle text-muted mb-4">
                        Browse thousands of verified hotels and find your perfect stay
                    </p>
                    <Link to="/hotels" className="btn btn-secondary btn-lg">
                        {t('browseAll')}
                    </Link>
                </div>
            </section>
        </div>
    );
};

export default Home;
