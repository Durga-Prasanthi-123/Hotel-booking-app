import React, { useState, useEffect, useRef } from 'react';
import api from '../services/api';
import { useLanguage } from '../context/LanguageContext';

const langMap = {
    en: 'en-US',
    hi: 'hi-IN',
    te: 'te-IN',
    ta: 'ta-IN',
    kn: 'kn-IN'
};

const VoiceAssistant = ({ isOpen, onClose, onAction, externalMessage }) => {
    const { language, t } = useLanguage();
    const [isListening, setIsListening] = useState(false);
    const [isSpeaking, setIsSpeaking] = useState(false);
    const [displayText, setDisplayText] = useState(t('tapToSpeak'));
    const [subtitle, setSubtitle] = useState(t('howCanIHelp'));
    const [isSupported, setIsSupported] = useState(true);
    const [results, setResults] = useState([]);
    const [showDatePicker, setShowDatePicker] = useState(false);
    const [conversationHistory, setConversationHistory] = useState([]);
    const [isThinking, setIsThinking] = useState(false);

    const recognitionRef = useRef(null);
    const speechRef = useRef(null);
    const resultsRef = useRef(null);

    // Initialize Speech Recognition Support Check
    useEffect(() => {
        const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
        if (!SpeechRecognition) {
            setIsSupported(false);
        }

        // Heartbeat to keep TTS alive
        const interval = setInterval(() => {
            if (window.speechSynthesis && window.speechSynthesis.speaking) {
                window.speechSynthesis.pause();
                window.speechSynthesis.resume();
            }
        }, 5000);

        return () => {
            clearInterval(interval);
            window.speechSynthesis.cancel();
            if (recognitionRef.current) recognitionRef.current.abort();
        };
    }, []);

    // React to language changes
    useEffect(() => {
        if (!isListening && !isSpeaking && !externalMessage && results.length === 0) {
            setDisplayText(t('tapToSpeak'));
            setSubtitle(t('howCanIHelp'));
        }
    }, [language, t]);

    // Handle External Messages (e.g., Booking Confirmation)
    useEffect(() => {
        if (isOpen && 'speechSynthesis' in window) {
            // "Unlock" TTS on user gesture (the button click that opened this)
            const utterance = new SpeechSynthesisUtterance(' ');
            utterance.volume = 0;
            window.speechSynthesis.speak(utterance);
        }

        if (externalMessage && isOpen) {
            setDisplayText(externalMessage);
            setSubtitle(t('confirmation'));
            setResults([]);
            setShowDatePicker(false);

            // Speak the confirmation
            setTimeout(() => {
                speak(externalMessage);
            }, 500);
        }
    }, [externalMessage, isOpen, t]);

    const speak = (text, onEndCallback) => {
        if (!('speechSynthesis' in window)) return;

        window.speechSynthesis.cancel();

        // Chrome bug: sometimes it gets stuck in 'paused' state internally
        if (window.speechSynthesis.paused) {
            window.speechSynthesis.resume();
        }

        // Remove emojis for better TTS compatibility
        const cleanText = text.replace(/[\u{1F600}-\u{1F64F}\u{1F300}-\u{1F5FF}\u{1F680}-\u{1F6FF}\u{2600}-\u{26FF}\u{2700}-\u{27BF}]/gu, '');

        const utterance = new SpeechSynthesisUtterance(cleanText);
        const targetLang = langMap[language] || 'en-US';
        utterance.lang = targetLang;

        const voices = window.speechSynthesis.getVoices();
        let voice = voices.find(v => v.lang === targetLang || v.lang.startsWith(targetLang.split('-')[0]));

        if (!voice || language === 'en') {
            voice = voices.find(v =>
                v.name.includes('Google US English') ||
                v.name.includes('Samantha') ||
                v.name.includes('Female') ||
                v.lang === 'en-US'
            ) || voices[0];
        }

        if (voice) utterance.voice = voice;
        utterance.rate = 1.0;
        utterance.pitch = 1.0;

        utterance.onstart = () => {
            setIsSpeaking(true);
            setSubtitle(t('speaking'));
        };

        utterance.onend = () => {
            setIsSpeaking(false);
            setSubtitle(t('tapToFollowUp'));
            speechRef.current = null;
            if (onEndCallback) onEndCallback();
        };

        utterance.onerror = (e) => {
            console.error("Voice Assistant TTS Error:", e.error);
            setIsSpeaking(false);
            if (e.error !== 'interrupted') {
                window.speechSynthesis.cancel();
            }
        };

        speechRef.current = utterance;

        // Small delay to let cancel() finish
        setTimeout(() => {
            window.speechSynthesis.speak(utterance);
        }, 50);
    };

    const startListening = async () => {
        if (isSpeaking) {
            window.speechSynthesis.cancel();
            setIsSpeaking(false);
        }
        setResults([]);
        setShowDatePicker(false);

        const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
        if (!SpeechRecognition) return;

        // Request permission explicitly for better UX and reliability
        try {
            const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
            stream.getTracks().forEach(track => track.stop());
        } catch (err) {
            console.error("Mic Permission Denied:", err);
            setSubtitle(t('micBlocked'));
            return;
        }

        if (recognitionRef.current) {
            try { recognitionRef.current.abort(); } catch (e) { }
        }

        const recognition = new SpeechRecognition();
        recognition.continuous = false;
        recognition.lang = langMap[language] || 'en-US';
        recognition.interimResults = true;

        recognition.onstart = () => {
            setIsListening(true);
            setDisplayText(t('listening') + "...");
            setSubtitle(t('listeningReady'));
        };

        recognition.onresult = (event) => {
            const transcript = Array.from(event.results)
                .map(result => result[0])
                .map(result => result.transcript)
                .join('');
            setDisplayText(transcript);
            if (event.results[0].isFinal) {
                handleUserQuery(transcript);
            }
        };

        recognition.onerror = (event) => {
            console.error("Speech Error:", event.error);
            setIsListening(false);
            setDisplayText(t('ready'));
            if (event.error === 'not-allowed') {
                setSubtitle(t('micBlocked'));
            } else {
                setSubtitle(t('noSound'));
            }
        };

        recognition.onend = () => {
            setIsListening(false);
        };

        recognitionRef.current = recognition;
        try {
            recognition.start();
        } catch (e) {
            console.warn("Recognition start failed:", e);
        }
    };

    const handleUserQuery = async (query) => {
        if (!query.trim()) return;

        setIsThinking(true);
        setSubtitle(t('thinking') + "...");

        try {
            const response = await api.post('/agent/chat', {
                query,
                history: conversationHistory,
                language // Pass language to backend
            });

            const data = response.data;
            setDisplayText(data.response_text);
            setIsThinking(false);

            // Update Conversation History
            const newHistory = [
                ...conversationHistory,
                { role: 'user', content: query },
                { role: 'bot', content: data.response_text }
            ];
            setConversationHistory(newHistory.slice(-10)); // Keep last 10 turns

            if (data.results && data.results.length > 0) {
                setResults(data.results);
                setTimeout(() => {
                    resultsRef.current?.scrollIntoView({ behavior: 'smooth' });
                }, 100);
            }

            if (data.action_required === 'collect_info') {
                setShowDatePicker(true);
            }

            // Enhanced flow: Open booking confirmation immediately after speaking
            speak(data.response_text, () => {
                if (data.action === "open_booking_modal" && onAction) {
                    onAction(data.action, data.booking_payload);
                    onClose();
                }
            });

        } catch (error) {
            console.error(error);
            setIsThinking(false);
            const errMsg = t('errorConnecting');
            setDisplayText(errMsg);
            speak(errMsg);
        }
    };

    if (!isOpen) return null;

    return (
        <div className="voice-assistant-overlay animate-fade-in">
            <button className="voice-close-btn" onClick={onClose}>&times;</button>

            <div style={{
                flex: 1,
                width: '100%',
                display: 'flex',
                flexDirection: 'column',
                alignItems: 'center',
                padding: '80px 24px 40px 24px',
                overflowY: 'auto',
                scrollbarWidth: 'none',
                msOverflowStyle: 'none'
            }}>
                <div className="voice-orb-container" onClick={(isListening || isThinking) ? () => { } : startListening} style={{
                    cursor: 'pointer',
                    transform: (results.length > 0 || showDatePicker) ? 'scale(0.6)' : 'scale(1)',
                    transition: 'all 0.5s ease',
                    marginBottom: '24px',
                    flexShrink: 0
                }}>
                    <div className="sound-wave-container">
                        {(isListening || isSpeaking || isThinking) && (
                            <>
                                <div className="wave"></div>
                                <div className="wave"></div>
                                <div className="wave"></div>
                                <div className="wave"></div>
                            </>
                        )}
                    </div>
                    <div className={`voice-orb ${isListening ? 'listening' : ''} ${isSpeaking ? 'speaking' : ''} ${isThinking ? 'thinking' : ''}`}></div>
                </div>

                <div className="voice-text-display" style={{
                    fontSize: (results.length > 0 || showDatePicker) ? '1.4rem' : '1.8rem',
                    marginBottom: '20px',
                    padding: '0 12px',
                    flexShrink: 0,
                    height: 'auto',
                    minHeight: '3.6rem',
                    lineHeight: '1.4'
                }}>
                    {displayText}
                </div>

                <div className="voice-subtitle">
                    {isSupported ? subtitle : t('notSupported')}
                </div>

                {showDatePicker && (
                    <div className="glass animate-fade-in-up" style={{
                        width: '90%',
                        maxWidth: '400px',
                        padding: '25px',
                        borderRadius: '20px',
                        marginTop: '20px',
                        border: '1px solid rgba(255,255,255,0.3)',
                        color: 'white'
                    }}>
                        <h3 style={{ marginBottom: '20px', textAlign: 'center' }}>{t('selectDates')} 📅</h3>
                        <div style={{ display: 'flex', flexDirection: 'column', gap: '15px' }}>
                            <div>
                                <label style={{ display: 'block', fontSize: '0.9rem', marginBottom: '5px' }}>{t('checkIn')}</label>
                                <input
                                    type="date"
                                    id="voice-checkin"
                                    min={new Date().toISOString().split('T')[0]}
                                    style={{ width: '100%', padding: '12px', borderRadius: '10px', border: 'none', background: 'rgba(255,255,255,0.1)', color: 'white' }}
                                />
                            </div>
                            <div>
                                <label style={{ display: 'block', fontSize: '0.9rem', marginBottom: '5px' }}>{t('checkOut')}</label>
                                <input
                                    type="date"
                                    id="voice-checkout"
                                    min={new Date().toISOString().split('T')[0]}
                                    style={{ width: '100%', padding: '12px', borderRadius: '10px', border: 'none', background: 'rgba(255,255,255,0.1)', color: 'white' }}
                                />
                            </div>
                            <button
                                onClick={() => {
                                    const start = document.getElementById('voice-checkin').value;
                                    const end = document.getElementById('voice-checkout').value;
                                    if (start && end) {
                                        handleUserQuery(`${t('checkIn')}: ${start}, ${t('checkOut')}: ${end}`);
                                        setShowDatePicker(false);
                                    } else {
                                        alert(t('selectDatesError'));
                                    }
                                }}
                                className="btn btn-primary"
                                style={{ marginTop: '10px', padding: '12px', fontWeight: 'bold' }}
                            >
                                {t('confirmAndContinue')}
                            </button>
                        </div>
                    </div>
                )}

                {results.length === 1 && displayText?.toLowerCase().includes("available") && !showDatePicker && (
                    <div className="glass animate-fade-in-up" style={{
                        width: '90%',
                        maxWidth: '400px',
                        padding: '20px',
                        borderRadius: '20px',
                        marginTop: '20px',
                        textAlign: 'center',
                        border: '1px solid rgba(0, 255, 127, 0.4)',
                    }}>
                        <p style={{ color: '#00ff7f', fontWeight: 'bold', marginBottom: '15px' }}>
                            ✨ {t('availabilityConfirmed')}
                        </p>
                        <button
                            onClick={() => handleUserQuery("Yes, proceed with booking")}
                            className="btn btn-primary"
                            style={{ width: '100%', padding: '12px', fontWeight: 'bold' }}
                        >
                            {t('proceedToBook')}
                        </button>
                    </div>
                )}

                {results.length > 0 && (
                    <div ref={resultsRef} style={{
                        width: '100%',
                        maxWidth: '900px',
                        marginTop: '40px',
                        display: 'grid',
                        gridTemplateColumns: 'repeat(auto-fit, minmax(280px, 1fr))',
                        gap: '24px',
                        padding: '0 10px 60px 10px'
                    }}>
                        {results.map((hotel, idx) => (
                            <div key={idx} className="glass" style={{
                                padding: '20px',
                                borderRadius: '15px',
                                color: 'white',
                                textAlign: 'left',
                                border: '1px solid rgba(255,255,255,0.2)',
                                animation: `fadeInUp 0.5s ease forwards ${idx * 0.1}s`,
                                opacity: 0
                            }}>
                                <h3 style={{ margin: '0 0 10px 0', fontSize: '1.2rem' }}>{hotel.name}</h3>
                                <p style={{ margin: '5px 0', fontSize: '0.9rem', color: 'rgba(255,255,255,0.8)' }}>
                                    📍 {hotel.location}
                                </p>
                                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginTop: '15px' }}>
                                    <span style={{ fontWeight: 'bold', fontSize: '1.1rem' }}>₹{hotel.price_per_night}/{t('night') || 'night'}</span>
                                    <button
                                        onClick={() => handleUserQuery(`Book ${hotel.name}`)}
                                        className="btn btn-primary"
                                        style={{ padding: '0.5rem 1rem', fontSize: '0.8rem' }}
                                    >
                                        {t('bookNow')}
                                    </button>
                                </div>
                            </div>
                        ))}
                    </div>
                )}

                <div style={{ marginTop: 'auto', padding: '40px 0', display: 'flex', gap: '20px' }}>
                    {!isListening && !isSpeaking && (
                        <button
                            onClick={startListening}
                            className="btn btn-primary"
                            style={{ borderRadius: '50px', padding: '0.8rem 2.5rem', boxShadow: '0 10px 20px rgba(0,0,0,0.2)' }}
                        >
                            🎤 {t('tapToSpeak')}
                        </button>
                    )}
                    {(isListening || isSpeaking) && (
                        <button
                            onClick={() => {
                                if (recognitionRef.current) recognitionRef.current.abort();
                                window.speechSynthesis.cancel();
                                setIsListening(false);
                                setIsSpeaking(false);
                                setDisplayText(t('ready'));
                            }}
                            className="btn btn-outline"
                            style={{ borderRadius: '50px', padding: '0.8rem 2.5rem', color: 'white', borderColor: 'rgba(255,255,255,0.5)' }}
                        >
                            🛑 {t('stop')}
                        </button>
                    )}
                </div>
            </div>
        </div>
    );
};

export default VoiceAssistant;
