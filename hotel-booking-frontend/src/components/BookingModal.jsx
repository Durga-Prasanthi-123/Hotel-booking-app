import React, { useState } from 'react';
import Button from './ui/Button';
import { useLanguage } from '../context/LanguageContext';

const BookingModal = ({ isOpen, onClose, onBook, hotelName, initialData = {} }) => {
    const { t } = useLanguage();

    // Initialize state with defaults or provided initialData
    const [checkIn, setCheckIn] = useState(initialData.check_in || '');
    const [checkOut, setCheckOut] = useState(initialData.check_out || '');
    const [guests, setGuests] = useState(initialData.guests || 1);
    const [roomType, setRoomType] = useState('Standard');
    const [numRooms, setNumRooms] = useState(1);

    // Guest Information
    const [guestName, setGuestName] = useState('');
    const [guestEmail, setGuestEmail] = useState('');
    const [guestPhone, setGuestPhone] = useState('');
    const [guestAge, setGuestAge] = useState('');
    const [specialRequests, setSpecialRequests] = useState('');

    // Update state when initialData changes (e.g., when opening modal from chat)
    React.useEffect(() => {
        if (isOpen && initialData) {
            if (initialData.check_in) setCheckIn(initialData.check_in);
            if (initialData.check_out) setCheckOut(initialData.check_out);
            if (initialData.guests) setGuests(initialData.guests);
        }
    }, [isOpen, initialData]);

    const [error, setError] = useState('');

    if (!isOpen) return null;

    const handleSubmit = (e) => {
        e.preventDefault();
        setError('');

        if (!checkIn || !checkOut) {
            setError(t('selectDatesError'));
            return;
        }

        if (new Date(checkOut) <= new Date(checkIn)) {
            setError(t('checkoutAfterCheckin'));
            return;
        }

        if (!guestName || !guestEmail || !guestPhone) {
            setError(t('fillGuestInfo'));
            return;
        }

        // Email validation
        const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
        if (!emailRegex.test(guestEmail)) {
            setError(t('invalidEmail'));
            return;
        }

        // Phone validation (basic)
        const phoneRegex = /^[0-9]{10}$/;
        if (!phoneRegex.test(guestPhone.replace(/[\s-]/g, ''))) {
            setError(t('invalidPhone'));
            return;
        }

        onBook({
            check_in: new Date(checkIn).toISOString(),
            check_out: new Date(checkOut).toISOString(),
            guests: parseInt(guests),
            room_type: roomType,
            num_rooms: parseInt(numRooms),
            guest_name: guestName,
            guest_email: guestEmail,
            guest_phone: guestPhone,
            guest_age: guestAge ? parseInt(guestAge) : null,
            special_requests: specialRequests || null
        });
    };

    return (
        <div style={{
            position: 'fixed',
            top: 0,
            left: 0,
            right: 0,
            bottom: 0,
            backgroundColor: 'rgba(0, 0, 0, 0.5)',
            display: 'flex',
            justifyContent: 'center',
            alignItems: 'center',
            zIndex: 1000,
            overflowY: 'auto',
            padding: '2rem 1rem'
        }}>
            <div style={{
                backgroundColor: 'white',
                padding: '2rem',
                borderRadius: '8px',
                width: '100%',
                maxWidth: '600px',
                position: 'relative',
                maxHeight: '90vh',
                overflowY: 'auto'
            }}>
                <h2 style={{ marginTop: 0 }}>{t('bookHotel', { hotel: hotelName })}</h2>
                {error && <div style={{ color: 'red', marginBottom: '1rem', backgroundColor: '#fee', padding: '0.5rem', borderRadius: '4px' }}>{error}</div>}

                <form onSubmit={handleSubmit}>
                    {/* Booking Details Section */}
                    <div style={{ marginBottom: '1.5rem', paddingBottom: '1rem', borderBottom: '2px solid #f0f0f0' }}>
                        <h3 style={{ marginTop: 0, marginBottom: '1rem', color: '#333' }}>{t('bookingDetails')}</h3>

                        <div style={{ marginBottom: '1rem' }}>
                            <label style={{ display: 'block', marginBottom: '0.5rem', fontWeight: '500' }}>{t('checkIn')}</label>
                            <input
                                type="date"
                                value={checkIn}
                                onChange={(e) => setCheckIn(e.target.value)}
                                style={{ width: '100%', padding: '0.5rem', border: '1px solid #ddd', borderRadius: '4px' }}
                                required
                            />
                        </div>

                        <div style={{ marginBottom: '1rem' }}>
                            <label style={{ display: 'block', marginBottom: '0.5rem', fontWeight: '500' }}>{t('checkOut')}</label>
                            <input
                                type="date"
                                value={checkOut}
                                onChange={(e) => setCheckOut(e.target.value)}
                                style={{ width: '100%', padding: '0.5rem', border: '1px solid #ddd', borderRadius: '4px' }}
                                required
                            />
                        </div>

                        <div style={{ display: 'flex', gap: '1rem', marginBottom: '1rem' }}>
                            <div style={{ flex: 1 }}>
                                <label style={{ display: 'block', marginBottom: '0.5rem', fontWeight: '500' }}>{t('guests')}</label>
                                <input
                                    type="number"
                                    min="1"
                                    value={guests}
                                    onChange={(e) => setGuests(e.target.value)}
                                    style={{ width: '100%', padding: '0.5rem', border: '1px solid #ddd', borderRadius: '4px' }}
                                    required
                                />
                            </div>
                            <div style={{ flex: 1 }}>
                                <label style={{ display: 'block', marginBottom: '0.5rem', fontWeight: '500' }}>{t('rooms')}</label>
                                <input
                                    type="number"
                                    min="1"
                                    value={numRooms}
                                    onChange={(e) => setNumRooms(e.target.value)}
                                    style={{ width: '100%', padding: '0.5rem', border: '1px solid #ddd', borderRadius: '4px' }}
                                    required
                                />
                            </div>
                        </div>

                        <div style={{ marginBottom: '0' }}>
                            <label style={{ display: 'block', marginBottom: '0.5rem', fontWeight: '500' }}>{t('roomType')}</label>
                            <select
                                value={roomType}
                                onChange={(e) => setRoomType(e.target.value)}
                                style={{ width: '100%', padding: '0.5rem', border: '1px solid #ddd', borderRadius: '4px' }}
                            >
                                <option value="Standard">{t('standard')}</option>
                                <option value="Deluxe">{t('deluxe')}</option>
                                <option value="Suite">{t('suite')}</option>
                            </select>
                        </div>
                    </div>

                    {/* Guest Information Section */}
                    <div style={{ marginBottom: '1.5rem' }}>
                        <h3 style={{ marginTop: 0, marginBottom: '1rem', color: '#333' }}>{t('guestInformation')}</h3>

                        <div style={{ marginBottom: '1rem' }}>
                            <label style={{ display: 'block', marginBottom: '0.5rem', fontWeight: '500' }}>
                                {t('fullName')} <span style={{ color: 'red' }}>*</span>
                            </label>
                            <input
                                type="text"
                                value={guestName}
                                onChange={(e) => setGuestName(e.target.value)}
                                placeholder="John Doe"
                                style={{ width: '100%', padding: '0.5rem', border: '1px solid #ddd', borderRadius: '4px' }}
                                required
                            />
                        </div>

                        <div style={{ marginBottom: '1rem' }}>
                            <label style={{ display: 'block', marginBottom: '0.5rem', fontWeight: '500' }}>
                                {t('email')} <span style={{ color: 'red' }}>*</span>
                            </label>
                            <input
                                type="email"
                                value={guestEmail}
                                onChange={(e) => setGuestEmail(e.target.value)}
                                placeholder="john@example.com"
                                style={{ width: '100%', padding: '0.5rem', border: '1px solid #ddd', borderRadius: '4px' }}
                                required
                            />
                        </div>

                        <div style={{ display: 'flex', gap: '1rem', marginBottom: '1rem' }}>
                            <div style={{ flex: 1 }}>
                                <label style={{ display: 'block', marginBottom: '0.5rem', fontWeight: '500' }}>
                                    {t('phone')} <span style={{ color: 'red' }}>*</span>
                                </label>
                                <input
                                    type="tel"
                                    value={guestPhone}
                                    onChange={(e) => setGuestPhone(e.target.value)}
                                    placeholder="1234567890"
                                    style={{ width: '100%', padding: '0.5rem', border: '1px solid #ddd', borderRadius: '4px' }}
                                    required
                                />
                            </div>
                            <div style={{ flex: 1 }}>
                                <label style={{ display: 'block', marginBottom: '0.5rem', fontWeight: '500' }}>{t('age')}</label>
                                <input
                                    type="number"
                                    min="1"
                                    max="120"
                                    value={guestAge}
                                    onChange={(e) => setGuestAge(e.target.value)}
                                    placeholder="Optional"
                                    style={{ width: '100%', padding: '0.5rem', border: '1px solid #ddd', borderRadius: '4px' }}
                                />
                            </div>
                        </div>

                        <div style={{ marginBottom: '0' }}>
                            <label style={{ display: 'block', marginBottom: '0.5rem', fontWeight: '500' }}>{t('specialRequests')}</label>
                            <textarea
                                value={specialRequests}
                                onChange={(e) => setSpecialRequests(e.target.value)}
                                placeholder="Any special requirements? (Optional)"
                                rows="3"
                                style={{ width: '100%', padding: '0.5rem', border: '1px solid #ddd', borderRadius: '4px', resize: 'vertical' }}
                            />
                        </div>
                    </div>

                    <div style={{ display: 'flex', gap: '1rem', justifyContent: 'flex-end' }}>
                        <button
                            type="button"
                            onClick={onClose}
                            style={{
                                padding: '0.5rem 1rem',
                                backgroundColor: '#f1f3f5',
                                color: '#495057',
                                border: '1px solid #dee2e6',
                                borderRadius: '4px',
                                cursor: 'pointer',
                                fontWeight: '500'
                            }}
                        >
                            {t('cancel')}
                        </button>
                        <button
                            type="submit"
                            style={{
                                padding: '0.5rem 1rem',
                                backgroundColor: '#007bff',
                                color: 'white',
                                border: 'none',
                                borderRadius: '4px',
                                cursor: 'pointer',
                                fontWeight: '600'
                            }}
                        >
                            {t('payAndConfirm')}
                        </button>
                    </div>
                </form>
            </div>
        </div>
    );
};

export default BookingModal;
