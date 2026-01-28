import { useState } from 'react';
import { BrowserRouter as Router, Routes, Route } from 'react-router-dom';
import { AuthProvider } from './context/AuthContext';
import { LanguageProvider } from './context/LanguageContext';
import Navbar from './components/Navbar';
import Home from './pages/Home';
import Login from './pages/Login';
import Register from './pages/Register';
import HotelList from './pages/HotelList';
import Booking from './pages/Booking';
import Profile from './pages/Profile';
import AgentChat from './components/AgentChat';
import VoiceAssistant from './components/VoiceAssistant';
import BookingModal from './components/BookingModal';
import { useLanguage } from './context/LanguageContext';
import api from './services/api';

function App() {
    const { t } = useLanguage();
    const [isVoiceOpen, setIsVoiceOpen] = useState(false);

    // Global Booking Modal State
    const [bookingModalOpen, setBookingModalOpen] = useState(false);
    const [bookingData, setBookingData] = useState(null);
    const [externalVoiceMessage, setExternalVoiceMessage] = useState("");

    const handleAction = (action, payload) => {
        if (action === "open_booking_modal") {
            setBookingData(payload);
            setBookingModalOpen(true);
        }
    };

    const handleBook = async (modalData) => {
        try {
            const payload = {
                ...modalData,
                hotel_id: bookingData.hotel_id,
                total_price: bookingData.price * (modalData.num_rooms || 1)
            };
            await api.post('/bookings', payload);
            setBookingModalOpen(false);

            // Trigger Voice Confirmation
            const confirmMsg = t('bookingSuccess', { hotel: bookingData.hotel_name }) || `Success! Your booking at ${bookingData.hotel_name} is confirmed.`;
            setExternalVoiceMessage(confirmMsg);
            setIsVoiceOpen(true);

            setBookingData(null);
        } catch (err) {
            console.error(err);
            alert(t('bookingFailed') || "Failed to complete booking.");
        }
    };

    return (
        <Router>
            <AuthProvider>
                <div className="app-container">
                    <Navbar onVoiceClick={() => setIsVoiceOpen(true)} />
                    <main className="main-content">
                        <Routes>
                            <Route path="/" element={<Home />} />
                            <Route path="/login" element={<Login />} />
                            <Route path="/register" element={<Register />} />
                            <Route path="/hotels" element={<HotelList />} />
                            <Route path="/bookings" element={<Booking />} />
                            <Route path="/profile" element={<Profile />} />
                        </Routes>
                    </main>

                    <AgentChat onAction={handleAction} />

                    <VoiceAssistant
                        isOpen={isVoiceOpen}
                        onClose={() => {
                            setIsVoiceOpen(false);
                            setExternalVoiceMessage("");
                        }}
                        onAction={handleAction}
                        externalMessage={externalVoiceMessage}
                    />

                    {bookingModalOpen && (
                        <BookingModal
                            isOpen={bookingModalOpen}
                            onClose={() => setBookingModalOpen(false)}
                            hotel={bookingData}
                            onBook={handleBook}
                        />
                    )}
                </div>
            </AuthProvider>
        </Router>
    );
}

export default App;
