import React, { useEffect, useState, useContext } from 'react';
import { useNavigate } from 'react-router-dom';
import api from '../services/api';
import { AuthContext } from '../context/AuthContext';
import { useLanguage } from '../context/LanguageContext';
import Button from '../components/ui/Button';
import BookingModal from '../components/BookingModal';
import PaymentModal from '../components/PaymentModal';
import HotelDetailsModal from '../components/HotelDetailsModal';

const HotelList = () => {
    const { t } = useLanguage();
    const [hotels, setHotels] = useState([]);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState(null);
    const [isModalOpen, setIsModalOpen] = useState(false);
    const [isPaymentModalOpen, setIsPaymentModalOpen] = useState(false);
    const [isDetailsOpen, setIsDetailsOpen] = useState(false);
    const [selectedHotel, setSelectedHotel] = useState(null);
    const [pendingBookingData, setPendingBookingData] = useState(null);
    const { user } = useContext(AuthContext);
    const navigate = useNavigate();

    useEffect(() => {
        const fetchHotels = async () => {
            try {
                const response = await api.get('/hotels', {
                    params: { location: 'Hyderabad' }
                });
                setHotels(response.data);
            } catch (error) {
                console.error('Failed to fetch hotels', error);
                setError('Failed to load hotels. Please try again later.');
            } finally {
                setLoading(false);
            }
        };

        fetchHotels();
    }, []);

    const handleBookClick = (hotel) => {
        if (!user) {
            navigate('/login');
            return;
        }
        setSelectedHotel(hotel);
        setIsModalOpen(true);
        setIsDetailsOpen(false); // Close details if open
    };

    const handleViewDetails = (hotel) => {
        setSelectedHotel(hotel);
        setIsDetailsOpen(true);
    };

    const handleConfirmBooking = (bookingData) => {
        setPendingBookingData(bookingData);
        setIsModalOpen(false);
        setIsPaymentModalOpen(true);
    };

    const handlePaymentConfirmation = async (paymentData) => {
        try {
            await api.post('/bookings', {
                hotel_id: selectedHotel.id,
                ...pendingBookingData,
                payment_method: paymentData.payment_method,
                payment_status: paymentData.status,
                amount_paid: paymentData.amount,
                transaction_id: paymentData.transaction_id
            });
            alert(`Payment successful! \nTransaction ID: ${paymentData.transaction_id}\nAmount: ₹${paymentData.amount.toFixed(2)}\n\nYour booking is confirmed!`);
            setIsPaymentModalOpen(false);
            setSelectedHotel(null);
            setPendingBookingData(null);
        } catch (error) {
            console.error('Booking error:', error);
            const message = error.response?.data?.detail || error.message || 'Booking failed';
            alert('Payment successful but booking failed: ' + message);
        }
    };

    if (loading) return (
        <div style={{ display: 'flex', justifyContent: 'center', alignItems: 'center', height: '100vh', fontSize: '1.2rem', color: '#007bff' }}>
            <div className="spinner"></div> {t('loading') || 'Loading...'}
        </div>
    );

    if (error) return (
        <div className="container" style={{ textAlign: 'center', marginTop: '5rem' }}>
            <div style={{ color: '#dc3545', fontSize: '1.5rem', marginBottom: '1rem' }}>⚠️ {error}</div>
            <Button onClick={() => window.location.reload()}>{t('retry') || 'Retry'}</Button>
        </div>
    );

    // Reliable Image Collections (Unsplash IDs)
    const bedroomImages = [
        '1611892440504-42a792e24d32', '1595526114035-0d45ed16cfbf', '1560448204-e02f11c3d0e2',
        '1590490360182-c33d57733427', '1505693416388-b0346efee535', '1566665797739-1674de7a421a',
        '1578683010236-d716f9a3f461', '1598928506311-c55ded91a20c', '1618773928121-c32242e63f39',
        '1540518614846-7eff4339f77d', '1596394516093-501ba68a0ba6'
    ];
    const poolImages = [
        '1566073771259-6a8506099945', '1584132967334-10e028bd69f7', '1520250497591-112f2f40a3f4',
        '1576013551627-0cc20b96c2a7', '1576013551627-0cc20b96c2a7', '1540541338287-41700207dee6'
    ];
    const lobbyImages = [
        '1566665797739-1674de7a421a', '1551882547-ff43c61f3635', '1445019980597-93fa8acb246c',
        '1571896349842-33c89424de2d', '1522771739844-6a9f6d5f14af'
    ];
    const restaurantImages = [
        '1514362545857-3bc16c4c7d1b', '1550966841-3ee3ac3d1f02', '1559339352-11d035aa65de',
        '1554118811-1e0d58224f24', '1517248135467-4c7ed9d421bb'
    ];

    const getHotelImages = (hotel, index) => {
        // If the backend already provided a list of images, use them
        if (hotel.images && Array.isArray(hotel.images) && hotel.images.length > 0) {
            const labels = [t('bedroom'), t('pool'), t('lobby'), t('restaurant'), t('exterior')];
            return hotel.images.map((src, idx) => ({
                type: labels[idx % labels.length] || `View ${idx + 1}`,
                src: src
            }));
        }

        const seedStr = hotel.id || hotel.name || "default";
        let hash = 0;
        for (let i = 0; i < seedStr.length; i++) {
            hash = ((hash << 5) - hash) + seedStr.charCodeAt(i);
            hash |= 0;
        }
        hash = Math.abs(hash + index);

        return [
            { type: t('bedroom') || 'Bedroom', src: `https://images.unsplash.com/photo-${bedroomImages[hash % bedroomImages.length]}?w=800&q=80` },
            { type: t('pool') || 'Pool', src: `https://images.unsplash.com/photo-${poolImages[(hash + 1) % poolImages.length]}?w=800&q=80` },
            { type: t('lobby') || 'Lobby', src: `https://images.unsplash.com/photo-${lobbyImages[(hash + 2) % lobbyImages.length]}?w=800&q=80` },
            { type: t('restaurant') || 'Restaurant', src: `https://images.unsplash.com/photo-${restaurantImages[(hash + 3) % restaurantImages.length]}?w=800&q=80` }
        ];
    };

    return (
        <div className="container" style={{ padding: '3rem 1rem' }}>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-end', marginBottom: '3rem' }}>
                <div>
                    <h2 className="gradient-text" style={{ fontSize: '3rem', fontWeight: '900', margin: 0 }}>{t('availableHotels')}</h2>
                    <p style={{ color: '#64748b', fontSize: '1.1rem', marginTop: '10px' }}>Discover unique stays for your next adventure.</p>
                </div>
            </div>

            {hotels.length === 0 ? (
                <div style={{ textAlign: 'center', padding: '5rem', backgroundColor: '#f8fafc', borderRadius: '30px' }}>
                    <div style={{ fontSize: '4rem', marginBottom: '1rem' }}>🏙️</div>
                    <p style={{ color: '#64748b', fontSize: '1.2rem' }}>{t('noHotels')}</p>
                </div>
            ) : (
                <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fill, minmax(380px, 1fr))', gap: '2.5rem' }}>
                    {hotels.map((hotel, index) => {
                        const images = getHotelImages(hotel, index);

                        return (
                            <div key={hotel.id} className="card shadow-hover" style={{
                                overflow: 'hidden',
                                padding: 0,
                                borderRadius: '24px',
                                display: 'flex',
                                flexDirection: 'column',
                                transition: 'all 0.4s ease',
                                border: '1px solid rgba(0,0,0,0.05)'
                            }}>
                                {/* Featured Image */}
                                <div style={{ height: '240px', position: 'relative' }}>
                                    <img
                                        src={images[0].src}
                                        alt={hotel.name}
                                        style={{ width: '100%', height: '100%', objectFit: 'cover' }}
                                    />
                                    <div style={{
                                        position: 'absolute',
                                        top: '15px',
                                        right: '15px',
                                        background: 'rgba(255,255,255,0.95)',
                                        padding: '5px 12px',
                                        borderRadius: '50px',
                                        fontSize: '0.85rem',
                                        fontWeight: '700',
                                        color: '#007bff',
                                        boxShadow: '0 4px 10px rgba(0,0,0,0.1)'
                                    }}>
                                        ★ {hotel.rating || '4.5'}
                                    </div>
                                </div>

                                <div style={{ padding: '24px', flex: 1, display: 'flex', flexDirection: 'column' }}>
                                    <h3 style={{ margin: '0 0 10px 0', fontSize: '1.5rem', fontWeight: '800', color: '#1e293b' }}>{hotel.name}</h3>

                                    <div style={{ display: 'flex', alignItems: 'center', gap: '5px', color: '#64748b', fontSize: '0.9rem', marginBottom: '15px' }}>
                                        <span>📍</span> {hotel.location}
                                    </div>

                                    <p className="text-muted" style={{
                                        fontSize: '0.95rem',
                                        marginBottom: '20px',
                                        color: '#475569',
                                        display: '-webkit-box',
                                        WebkitLineClamp: 2,
                                        WebkitBoxOrient: 'vertical',
                                        overflow: 'hidden',
                                        lineHeight: '1.6'
                                    }}>
                                        {hotel.description || "Experience unparalleled luxury and comfort at our premium location."}
                                    </p>

                                    <div style={{ marginTop: 'auto' }}>
                                        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-end', marginBottom: '20px' }}>
                                            <div>
                                                <div style={{ fontSize: '0.8rem', color: '#64748b', textTransform: 'uppercase', letterSpacing: '1px' }}>Price per night</div>
                                                <div style={{ fontSize: '1.5rem', fontWeight: '800', color: '#007bff' }}>₹{hotel.price_per_night}</div>
                                            </div>
                                            <div style={{ display: 'flex', gap: '8px' }}>
                                                {hotel.amenities.slice(0, 3).map((a, i) => (
                                                    <span key={i} title={a} style={{ background: '#f8fafc', width: '30px', height: '30px', borderRadius: '50%', display: 'flex', justifyContent: 'center', alignItems: 'center', fontSize: '12px', border: '1px solid #e2e8f0' }}>
                                                        {a.length > 2 ? a.substring(0, 1).toUpperCase() : a}
                                                    </span>
                                                ))}
                                            </div>
                                        </div>

                                        <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '12px' }}>
                                            <Button
                                                onClick={() => handleViewDetails(hotel)}
                                                style={{
                                                    background: 'transparent',
                                                    border: '2px solid #007bff',
                                                    color: '#007bff',
                                                    padding: '12px',
                                                    borderRadius: '14px',
                                                    fontWeight: '700'
                                                }}
                                            >
                                                {t('viewDetails') || 'Details'}
                                            </Button>
                                            <Button
                                                onClick={() => handleBookClick(hotel)}
                                                style={{
                                                    padding: '12px',
                                                    borderRadius: '14px',
                                                    fontWeight: '700'
                                                }}
                                            >
                                                {t('bookNow')}
                                            </Button>
                                        </div>
                                    </div>
                                </div>
                            </div>
                        )
                    })}
                </div>
            )}

            {isDetailsOpen && (
                <HotelDetailsModal
                    isOpen={isDetailsOpen}
                    onClose={() => setIsDetailsOpen(false)}
                    hotel={selectedHotel}
                    images={getHotelImages(selectedHotel, hotels.indexOf(selectedHotel))}
                    onBook={handleBookClick}
                />
            )}

            <BookingModal
                isOpen={isModalOpen}
                onClose={() => setIsModalOpen(false)}
                onBook={handleConfirmBooking}
                hotelName={selectedHotel?.name}
            />

            <PaymentModal
                isOpen={isPaymentModalOpen}
                onClose={() => {
                    setIsPaymentModalOpen(false);
                    setPendingBookingData(null);
                    setSelectedHotel(null);
                }}
                onPayment={handlePaymentConfirmation}
                bookingDetails={pendingBookingData}
                hotelPrice={selectedHotel?.price_per_night || 0}
            />
        </div>
    );
};

export default HotelList;
