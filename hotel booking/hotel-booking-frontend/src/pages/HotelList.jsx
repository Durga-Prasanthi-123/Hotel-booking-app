import React, { useEffect, useState, useContext } from 'react';
import { useNavigate } from 'react-router-dom';
import api from '../services/api';
import { AuthContext } from '../context/AuthContext';
import Button from '../components/ui/Button';
import BookingModal from '../components/BookingModal';
import PaymentModal from '../components/PaymentModal';

const HotelList = () => {
    const [hotels, setHotels] = useState([]);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState(null);
    const [isModalOpen, setIsModalOpen] = useState(false);
    const [isPaymentModalOpen, setIsPaymentModalOpen] = useState(false);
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
    };

    const handleConfirmBooking = (bookingData) => {
        console.log('Booking data collected:', bookingData);
        // Store booking data and move to payment
        setPendingBookingData(bookingData);
        setIsModalOpen(false);
        setIsPaymentModalOpen(true);
    };

    const handlePaymentConfirmation = async (paymentData) => {
        console.log('Processing payment with data:', paymentData);
        try {
            // Create booking with payment information
            const response = await api.post('/bookings', {
                hotel_id: selectedHotel.id,
                ...pendingBookingData,
                payment_method: paymentData.payment_method,
                payment_status: paymentData.status,
                amount_paid: paymentData.amount,
                transaction_id: paymentData.transaction_id
            });
            console.log('Booking response:', response);
            alert(`Payment successful! \\nTransaction ID: ${paymentData.transaction_id}\\nAmount: $${paymentData.amount.toFixed(2)}\\n\\nYour booking is confirmed!`);
            setIsPaymentModalOpen(false);
            setSelectedHotel(null);
            setPendingBookingData(null);
            // Optionally navigate to bookings page
            // navigate('/bookings');
        } catch (error) {
            console.error('Booking error:', error);
            const message = error.response?.data?.detail || error.message || 'Booking failed';
            alert('Payment successful but booking failed: ' + message);
        }
    };

    if (loading) return <div>Loading...</div>;
    if (error) return <div style={{ color: 'red' }}>{error}</div>;

    return (
        <div>
            <h2>Available Hotels</h2>
            {hotels.length === 0 ? (
                <p>No hotels found.</p>
            ) : (
                <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fill, minmax(300px, 1fr))', gap: '1.5rem' }}>
                    {hotels.map((hotel) => (
                        <div key={hotel.id} className="card" style={{ overflow: 'hidden', padding: 0 }}>
                            {hotel.image_url && (
                                <img
                                    src={hotel.image_url}
                                    alt={hotel.name}
                                    style={{
                                        width: '100%',
                                        height: '200px',
                                        objectFit: 'cover',
                                        borderRadius: '4px 4px 0 0'
                                    }}
                                    onError={(e) => {
                                        e.target.style.display = 'none';
                                    }}
                                />
                            )}
                            <div style={{ padding: '1rem' }}>
                                <h3 style={{ marginTop: 0 }}>{hotel.name}</h3>
                                <p>{hotel.description}</p>
                                <p><strong>Location:</strong> {hotel.location}</p>
                                <p><strong>Price:</strong> ${hotel.price_per_night}/night</p>
                                <p><strong>Amenities:</strong> {hotel.amenities.join(', ')}</p>
                                <Button onClick={() => handleBookClick(hotel)}>Book Now</Button>
                            </div>
                        </div>
                    ))}
                </div>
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
