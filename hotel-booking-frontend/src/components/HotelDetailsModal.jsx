import React, { useState } from 'react';
import { useLanguage } from '../context/LanguageContext';
import Button from './ui/Button';

const HotelDetailsModal = ({ isOpen, onClose, hotel, images, onBook }) => {
    const { t } = useLanguage();
    const [activeImage, setActiveImage] = useState(0);

    if (!isOpen || !hotel) return null;

    return (
        <div style={{
            position: 'fixed',
            top: 0,
            left: 0,
            right: 0,
            bottom: 0,
            backgroundColor: 'rgba(0,0,0,0.8)',
            display: 'flex',
            justifyContent: 'center',
            alignItems: 'center',
            zIndex: 2000,
            padding: '20px',
            backdropFilter: 'blur(8px)'
        }}>
            <div className="card" style={{
                width: '100%',
                maxWidth: '900px',
                maxHeight: '90vh',
                overflowY: 'auto',
                padding: 0,
                borderRadius: '24px',
                position: 'relative',
                display: 'flex',
                flexDirection: 'column',
                backgroundColor: '#fff'
            }}>
                {/* Close Button */}
                <button
                    onClick={onClose}
                    style={{
                        position: 'absolute',
                        top: '20px',
                        right: '20px',
                        background: 'rgba(255,255,255,0.9)',
                        border: 'none',
                        width: '40px',
                        height: '40px',
                        borderRadius: '50%',
                        cursor: 'pointer',
                        zIndex: 10,
                        fontSize: '20px',
                        fontWeight: 'bold',
                        display: 'flex',
                        justifyContent: 'center',
                        alignItems: 'center',
                        boxShadow: '0 4px 12px rgba(0,0,0,0.1)'
                    }}
                >
                    &times;
                </button>

                {/* Hero Image Section */}
                <div style={{ height: '400px', position: 'relative', overflow: 'hidden' }}>
                    <img
                        src={images[activeImage].src}
                        alt={hotel.name}
                        style={{ width: '100%', height: '100%', objectFit: 'cover', transition: 'all 0.5s ease' }}
                    />
                    <div style={{
                        position: 'absolute',
                        bottom: 0,
                        left: 0,
                        right: 0,
                        padding: '40px 30px 30px',
                        background: 'linear-gradient(transparent, rgba(0,0,0,0.8))',
                        color: 'white'
                    }}>
                        <h2 style={{ fontSize: '2.5rem', margin: 0, fontWeight: '800' }}>{hotel.name}</h2>
                        <div style={{ display: 'flex', gap: '15px', marginTop: '10px', alignItems: 'center' }}>
                            <span style={{ background: '#007bff', padding: '4px 12px', borderRadius: '50px', fontSize: '0.9rem' }}>
                                ★ {hotel.rating || '4.5'}
                            </span>
                            <span style={{ fontSize: '1.1rem', opacity: 0.9 }}>📍 {hotel.location}</span>
                        </div>
                    </div>
                </div>

                {/* Content Section */}
                <div style={{ padding: '30px', display: 'flex', flexDirection: 'column', gap: '30px' }}>
                    {/* Thumbnails */}
                    <div style={{ display: 'flex', gap: '12px', overflowX: 'auto', paddingBottom: '10px' }}>
                        {images.map((img, idx) => (
                            <div
                                key={idx}
                                onClick={() => setActiveImage(idx)}
                                style={{
                                    minWidth: '100px',
                                    height: '70px',
                                    borderRadius: '12px',
                                    overflow: 'hidden',
                                    cursor: 'pointer',
                                    border: activeImage === idx ? '3px solid #007bff' : '3px solid transparent',
                                    transition: 'all 0.2s'
                                }}
                            >
                                <img src={img.src} style={{ width: '100%', height: '100%', objectFit: 'cover' }} />
                            </div>
                        ))}
                    </div>

                    <div style={{ display: 'grid', gridTemplateColumns: '2fr 1fr', gap: '40px' }}>
                        {/* Details */}
                        <div>
                            <h4 style={{ fontSize: '1.2rem', marginBottom: '15px', color: '#1a202c' }}>{t('description') || 'Description'}</h4>
                            <p style={{ color: '#4a5568', lineHeight: '1.7', fontSize: '1rem' }}>
                                {hotel.description || "Experience unparalleled luxury and comfort at our premium location. We offer state-of-the-art facilities and personalized services to ensure your stay is memorable."}
                            </p>

                            <h4 style={{ fontSize: '1.2rem', marginTop: '25px', marginBottom: '15px', color: '#1a202c' }}>{t('amenities') || 'Amenities'}</h4>
                            <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '12px' }}>
                                {hotel.amenities.map((a, i) => (
                                    <div key={i} style={{ display: 'flex', alignItems: 'center', gap: '8px', color: '#4a5568' }}>
                                        <span style={{ color: '#007bff' }}>✔</span> {a}
                                    </div>
                                ))}
                            </div>
                        </div>

                        {/* Booking Summary Card */}
                        <div style={{
                            background: '#f8fafc',
                            padding: '24px',
                            borderRadius: '20px',
                            border: '1px solid #e2e8f0',
                            height: 'fit-content'
                        }}>
                            <div style={{ fontSize: '1.5rem', fontWeight: '800', marginBottom: '20px' }}>
                                ₹{hotel.price_per_night} <span style={{ fontSize: '1rem', fontWeight: '400', color: '#64748b' }}>/ night</span>
                            </div>

                            <div style={{ display: 'flex', flexDirection: 'column', gap: '15px', marginBottom: '25px' }}>
                                <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '0.9rem' }}>
                                    <span style={{ color: '#64748b' }}>Free Cancellation</span>
                                    <span style={{ color: '#10b981', fontWeight: '600' }}>Available</span>
                                </div>
                                <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '0.9rem' }}>
                                    <span style={{ color: '#64748b' }}>Breakfast Inclusive</span>
                                    <span style={{ color: '#007bff', fontWeight: '600' }}>Yes</span>
                                </div>
                            </div>

                            <Button
                                onClick={() => onBook(hotel)}
                                style={{ width: '100%', padding: '15px', fontSize: '1.1rem', borderRadius: '12px' }}
                            >
                                {t('bookNow')}
                            </Button>
                        </div>
                    </div>
                </div>
            </div>
        </div>
    );
};

export default HotelDetailsModal;
