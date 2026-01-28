import React, { useState } from 'react';
import Button from './ui/Button';

const PaymentModal = ({ isOpen, onClose, onPayment, bookingDetails, hotelPrice }) => {
    const [paymentMethod, setPaymentMethod] = useState('card');

    // Card Payment
    const [cardNumber, setCardNumber] = useState('');
    const [cardName, setCardName] = useState('');
    const [expiryDate, setExpiryDate] = useState('');
    const [cvv, setCvv] = useState('');

    // UPI Payment
    const [upiId, setUpiId] = useState('');

    const [error, setError] = useState('');
    const [processing, setProcessing] = useState(false);

    if (!isOpen || !bookingDetails) return null;

    // Calculate total amount
    const checkIn = new Date(bookingDetails.check_in);
    const checkOut = new Date(bookingDetails.check_out);
    const nights = Math.ceil((checkOut - checkIn) / (1000 * 60 * 60 * 24));
    const roomTotal = hotelPrice * bookingDetails.num_rooms * nights;
    const taxAmount = roomTotal * 0.12; // 12% tax
    const totalAmount = roomTotal + taxAmount;

    const handleSubmit = (e) => {
        e.preventDefault();
        setError('');
        setProcessing(true);

        // Validate based on payment method
        if (paymentMethod === 'card') {
            if (!cardNumber || !cardName || !expiryDate || !cvv) {
                setError('Please fill in all card details.');
                setProcessing(false);
                return;
            }

            // Basic card number validation (should be 16 digits)
            const cleanCard = cardNumber.replace(/\s/g, '');
            if (!/^\d{16}$/.test(cleanCard)) {
                setError('Card number must be 16 digits.');
                setProcessing(false);
                return;
            }

            // CVV validation
            if (!/^\d{3,4}$/.test(cvv)) {
                setError('Invalid CVV (3-4 digits required).');
                setProcessing(false);
                return;
            }
        } else if (paymentMethod === 'upi') {
            if (!upiId) {
                setError('Please enter your UPI ID.');
                setProcessing(false);
                return;
            }
            if (!upiId.includes('@')) {
                setError('Invalid UPI ID format (e.g., user@bank).');
                setProcessing(false);
                return;
            }
        }

        // Simulate payment processing
        setTimeout(() => {
            onPayment({
                payment_method: paymentMethod,
                amount: totalAmount,
                status: 'paid',
                transaction_id: 'TXN' + Date.now()
            });
            setProcessing(false);
        }, 1500);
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
            zIndex: 2000,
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
                <h2 style={{ marginTop: 0, color: '#333' }}>Complete Your Payment</h2>

                {/* Booking Summary */}
                <div style={{
                    backgroundColor: '#f8f9fa',
                    padding: '1rem',
                    borderRadius: '6px',
                    marginBottom: '1.5rem',
                    border: '1px solid #dee2e6'
                }}>
                    <h3 style={{ marginTop: 0, marginBottom: '1rem', color: '#495057' }}>Booking Summary</h3>
                    <div style={{ fontSize: '0.9rem', color: '#495057' }}>
                        <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '0.5rem' }}>
                            <span>Check-in:</span>
                            <strong>{new Date(bookingDetails.check_in).toLocaleDateString()}</strong>
                        </div>
                        <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '0.5rem' }}>
                            <span>Check-out:</span>
                            <strong>{new Date(bookingDetails.check_out).toLocaleDateString()}</strong>
                        </div>
                        <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '0.5rem' }}>
                            <span>Number of nights:</span>
                            <strong>{nights}</strong>
                        </div>
                        <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '0.5rem' }}>
                            <span>Rooms:</span>
                            <strong>{bookingDetails.num_rooms} × {bookingDetails.room_type}</strong>
                        </div>
                        <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '0.5rem' }}>
                            <span>Guests:</span>
                            <strong>{bookingDetails.guests}</strong>
                        </div>
                        <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '0.5rem' }}>
                            <span>Guest Name:</span>
                            <strong>{bookingDetails.guest_name}</strong>
                        </div>
                    </div>
                </div>

                {/* Price Breakdown */}
                <div style={{
                    backgroundColor: '#e7f3ff',
                    padding: '1rem',
                    borderRadius: '6px',
                    marginBottom: '1.5rem',
                    border: '1px solid #b3d9ff'
                }}>
                    <h3 style={{ marginTop: 0, marginBottom: '1rem', color: '#004085' }}>Price Details</h3>
                    <div style={{ fontSize: '0.9rem', color: '#004085' }}>
                        <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '0.5rem' }}>
                            <span>${hotelPrice}/night × {bookingDetails.num_rooms} room(s) × {nights} night(s)</span>
                            <span>${roomTotal.toFixed(2)}</span>
                        </div>
                        <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '0.5rem' }}>
                            <span>Taxes & Fees (12%)</span>
                            <span>${taxAmount.toFixed(2)}</span>
                        </div>
                        <div style={{
                            display: 'flex',
                            justifyContent: 'space-between',
                            marginTop: '0.5rem',
                            paddingTop: '0.5rem',
                            borderTop: '2px solid #004085',
                            fontSize: '1.1rem',
                            fontWeight: 'bold'
                        }}>
                            <span>Total Amount</span>
                            <span>${totalAmount.toFixed(2)}</span>
                        </div>
                    </div>
                </div>

                {error && <div style={{ color: 'red', marginBottom: '1rem', padding: '0.5rem', backgroundColor: '#fee', borderRadius: '4px' }}>{error}</div>}

                {/* Payment Method Selection */}
                <form onSubmit={handleSubmit}>
                    <div style={{ marginBottom: '1.5rem' }}>
                        <h3 style={{ marginTop: 0, marginBottom: '1rem', color: '#333' }}>Payment Method</h3>

                        <div style={{ display: 'flex', gap: '1rem', marginBottom: '1rem' }}>
                            <label style={{
                                flex: 1,
                                padding: '1rem',
                                border: paymentMethod === 'card' ? '2px solid #007bff' : '1px solid #ddd',
                                borderRadius: '6px',
                                cursor: 'pointer',
                                backgroundColor: paymentMethod === 'card' ? '#f0f8ff' : 'white'
                            }}>
                                <input
                                    type="radio"
                                    value="card"
                                    checked={paymentMethod === 'card'}
                                    onChange={(e) => setPaymentMethod(e.target.value)}
                                    style={{ marginRight: '0.5rem' }}
                                />
                                <strong>Credit/Debit Card</strong>
                            </label>

                            <label style={{
                                flex: 1,
                                padding: '1rem',
                                border: paymentMethod === 'upi' ? '2px solid #007bff' : '1px solid #ddd',
                                borderRadius: '6px',
                                cursor: 'pointer',
                                backgroundColor: paymentMethod === 'upi' ? '#f0f8ff' : 'white'
                            }}>
                                <input
                                    type="radio"
                                    value="upi"
                                    checked={paymentMethod === 'upi'}
                                    onChange={(e) => setPaymentMethod(e.target.value)}
                                    style={{ marginRight: '0.5rem' }}
                                />
                                <strong>UPI</strong>
                            </label>
                        </div>
                    </div>

                    {/* Card Payment Form */}
                    {paymentMethod === 'card' && (
                        <div style={{ marginBottom: '1.5rem', padding: '1rem', backgroundColor: '#f8f9fa', borderRadius: '6px' }}>
                            <div style={{ marginBottom: '1rem' }}>
                                <label style={{ display: 'block', marginBottom: '0.5rem', fontWeight: '500' }}>
                                    Card Number <span style={{ color: 'red' }}>*</span>
                                </label>
                                <input
                                    type="text"
                                    value={cardNumber}
                                    onChange={(e) => {
                                        const value = e.target.value.replace(/\s/g, '').replace(/(\d{4})/g, '$1 ').trim();
                                        setCardNumber(value);
                                    }}
                                    placeholder="1234 5678 9012 3456"
                                    maxLength="19"
                                    style={{ width: '100%', padding: '0.5rem', border: '1px solid #ddd', borderRadius: '4px' }}
                                    required
                                />
                            </div>

                            <div style={{ marginBottom: '1rem' }}>
                                <label style={{ display: 'block', marginBottom: '0.5rem', fontWeight: '500' }}>
                                    Cardholder Name <span style={{ color: 'red' }}>*</span>
                                </label>
                                <input
                                    type="text"
                                    value={cardName}
                                    onChange={(e) => setCardName(e.target.value)}
                                    placeholder="John Doe"
                                    style={{ width: '100%', padding: '0.5rem', border: '1px solid #ddd', borderRadius: '4px' }}
                                    required
                                />
                            </div>

                            <div style={{ display: 'flex', gap: '1rem' }}>
                                <div style={{ flex: 1 }}>
                                    <label style={{ display: 'block', marginBottom: '0.5rem', fontWeight: '500' }}>
                                        Expiry Date <span style={{ color: 'red' }}>*</span>
                                    </label>
                                    <input
                                        type="text"
                                        value={expiryDate}
                                        onChange={(e) => {
                                            let value = e.target.value.replace(/\D/g, '');
                                            if (value.length >= 2) {
                                                value = value.slice(0, 2) + '/' + value.slice(2, 4);
                                            }
                                            setExpiryDate(value);
                                        }}
                                        placeholder="MM/YY"
                                        maxLength="5"
                                        style={{ width: '100%', padding: '0.5rem', border: '1px solid #ddd', borderRadius: '4px' }}
                                        required
                                    />
                                </div>
                                <div style={{ flex: 1 }}>
                                    <label style={{ display: 'block', marginBottom: '0.5rem', fontWeight: '500' }}>
                                        CVV <span style={{ color: 'red' }}>*</span>
                                    </label>
                                    <input
                                        type="password"
                                        value={cvv}
                                        onChange={(e) => setCvv(e.target.value.replace(/\D/g, ''))}
                                        placeholder="123"
                                        maxLength="4"
                                        style={{ width: '100%', padding: '0.5rem', border: '1px solid #ddd', borderRadius: '4px' }}
                                        required
                                    />
                                </div>
                            </div>
                        </div>
                    )}

                    {/* UPI Payment Form */}
                    {paymentMethod === 'upi' && (
                        <div style={{ marginBottom: '1.5rem', padding: '1rem', backgroundColor: '#f8f9fa', borderRadius: '6px' }}>
                            <div style={{ marginBottom: '1rem' }}>
                                <label style={{ display: 'block', marginBottom: '0.5rem', fontWeight: '500' }}>
                                    UPI ID <span style={{ color: 'red' }}>*</span>
                                </label>
                                <input
                                    type="text"
                                    value={upiId}
                                    onChange={(e) => setUpiId(e.target.value)}
                                    placeholder="yourname@bank"
                                    style={{ width: '100%', padding: '0.5rem', border: '1px solid #ddd', borderRadius: '4px' }}
                                    required
                                />
                                <small style={{ color: '#666', display: 'block', marginTop: '0.25rem' }}>
                                    Enter your UPI ID (e.g., 9876543210@paytm)
                                </small>
                            </div>
                        </div>
                    )}

                    <div style={{ display: 'flex', gap: '1rem', justifyContent: 'flex-end' }}>
                        <button
                            type="button"
                            onClick={onClose}
                            disabled={processing}
                            style={{
                                padding: '0.75rem 1.5rem',
                                backgroundColor: '#ccc',
                                color: 'black',
                                border: 'none',
                                borderRadius: '4px',
                                cursor: processing ? 'not-allowed' : 'pointer',
                                fontSize: '1rem'
                            }}
                        >
                            Cancel
                        </button>
                        <button
                            type="submit"
                            disabled={processing}
                            style={{
                                padding: '0.75rem 1.5rem',
                                backgroundColor: processing ? '#6c757d' : '#28a745',
                                color: 'white',
                                border: 'none',
                                borderRadius: '4px',
                                cursor: processing ? 'not-allowed' : 'pointer',
                                fontSize: '1rem',
                                fontWeight: 'bold'
                            }}
                        >
                            {processing ? 'Processing...' : `Pay $${totalAmount.toFixed(2)}`}
                        </button>
                    </div>
                </form>
            </div>
        </div>
    );
};

export default PaymentModal;
