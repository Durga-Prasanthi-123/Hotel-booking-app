import React, { useState, useRef, useEffect } from 'react';
import api from '../services/api';
import Button from './ui/Button';
import { useLanguage } from '../context/LanguageContext';

const langMap = {
    en: 'en-US',
    hi: 'hi-IN',
    te: 'te-IN',
    ta: 'ta-IN',
    kn: 'kn-IN'
};

const AgentChat = ({ onAction }) => {
    const { language, t } = useLanguage();
    const [isOpen, setIsOpen] = useState(false);
    const [messages, setMessages] = useState([
        { type: 'bot', text: t('voiceAiWelcome') || 'Voice Agent: Click the mic 🎤 to speak your request. I\'ll speak back to you!' }
    ]);
    const [input, setInput] = useState('');
    const [isListening, setIsListening] = useState(false);
    const [isLoading, setIsLoading] = useState(false);
    const [isSupported, setIsSupported] = useState(true);
    const [connectionStatus, setConnectionStatus] = useState(t('ready'));
    const [lastError, setLastError] = useState(null);

    // Update initial message if it changes in code
    useEffect(() => {
        setMessages(prev => {
            if (prev.length > 0 && prev[0].type === 'bot' && (prev[0].text.startsWith("Voice Agent:") || prev[0].text.includes("🎤"))) {
                const newText = t('voiceAiWelcome');
                if (prev[0].text !== newText) {
                    const newMessages = [...prev];
                    newMessages[0] = { ...newMessages[0], text: newText };
                    return newMessages;
                }
            }
            return prev;
        });
    }, [language, t]);

    // Voice Recognition Setup
    const recognitionRef = useRef(null);

    // Cleanup on unmount only
    useEffect(() => {
        const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
        if (!SpeechRecognition) {
            setIsSupported(false);
        }

        return () => {
            if (recognitionRef.current) {
                try {
                    recognitionRef.current.abort();
                } catch (e) { }
            }
            window.speechSynthesis.cancel();
        };
    }, []);

    // Voice State 
    const [isMuted, setIsMuted] = useState(false);
    const [isSpeaking, setIsSpeaking] = useState(false);
    const [isPaused, setIsPaused] = useState(false);
    const [currentMessageIndex, setCurrentMessageIndex] = useState(null);
    const [audioEnabled, setAudioEnabled] = useState(false);
    const audioEnabledRef = useRef(false);

    // Ensure voices are loaded (Chrome quirk)
    useEffect(() => {
        if ('speechSynthesis' in window) {
            const handleVoicesChanged = () => {
                window.speechSynthesis.getVoices();
            };
            window.speechSynthesis.onvoiceschanged = handleVoicesChanged;
            return () => {
                window.speechSynthesis.onvoiceschanged = null;
            };
        }
    }, []);

    // Function to enable audio (requires user gesture)
    const enableAudio = () => {
        if ('speechSynthesis' in window && !audioEnabledRef.current) {
            // Cancel any pending speech first
            window.speechSynthesis.cancel();

            const utterance = new SpeechSynthesisUtterance(' ');
            utterance.volume = 0;

            // Dummy speak to "unlock" audio context in some browsers
            window.speechSynthesis.speak(utterance);

            audioEnabledRef.current = true;
            setAudioEnabled(true);
            console.log("Audio enabled via user gesture");
        }
    };

    const pauseSpeech = () => {
        if (window.speechSynthesis.speaking && !window.speechSynthesis.paused) {
            window.speechSynthesis.pause();
            setIsPaused(true);
        }
    };

    const resumeSpeech = () => {
        if (window.speechSynthesis.paused) {
            window.speechSynthesis.resume();
            setIsPaused(false);
        }
    };

    const stopSpeech = () => {
        window.speechSynthesis.cancel();
        setIsSpeaking(false);
        setIsPaused(false);
        setCurrentMessageIndex(null);
    };

    const [ttsDebug, setTtsDebug] = useState(t('ready'));
    const speechRef = useRef(null);

    // Heartbeat to keep TTS alive
    useEffect(() => {
        const interval = setInterval(() => {
            if (window.speechSynthesis && window.speechSynthesis.speaking) {
                window.speechSynthesis.pause();
                window.speechSynthesis.resume();
            }
        }, 5000);
        return () => clearInterval(interval);
    }, []);

    const speakMessage = (text, messageIndex) => {
        if (!('speechSynthesis' in window)) {
            setTtsDebug(t('notSupported'));
            return;
        }

        if (isMuted || !text) {
            return;
        }

        const doSpeak = () => {
            // Cancel current speech and clear queue
            window.speechSynthesis.cancel();

            // Chrome bug: sometimes it gets stuck in 'paused' state internally
            if (window.speechSynthesis.paused) {
                window.speechSynthesis.resume();
            }

            // Remove emojis and special characters that might trip up some TTS engines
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
            utterance.volume = 1.0;

            utterance.onstart = () => {
                setTtsDebug(t('speaking'));
                setIsSpeaking(true);
                setCurrentMessageIndex(messageIndex);
            };

            utterance.onend = () => {
                setTtsDebug(t('finished'));
                setIsSpeaking(false);
                setCurrentMessageIndex(null);
                // Clear reference
                speechRef.current = null;
            };

            utterance.onerror = (e) => {
                console.error("TTS Error Details:", e.error, e.message);
                setIsSpeaking(false);
                setCurrentMessageIndex(null);

                // If it was interrupted, it's usually fine (another speak started)
                // If it's a real error, try to reset the synthesis
                if (e.error !== 'interrupted') {
                    window.speechSynthesis.cancel();
                }
            };

            // Keep a reference to prevent garbage collection in some browsers
            speechRef.current = utterance;

            // Speak after a tiny delay to ensure cancel() has settled
            setTimeout(() => {
                window.speechSynthesis.speak(utterance);
            }, 50);
        };

        if (window.speechSynthesis.getVoices().length === 0) {
            window.speechSynthesis.onvoiceschanged = () => {
                doSpeak();
                window.speechSynthesis.onvoiceschanged = null;
            };
        } else {
            doSpeak();
        }
    };

    const startListening = async () => {
        const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
        if (!SpeechRecognition) return;

        if (recognitionRef.current) {
            try { recognitionRef.current.abort(); } catch (e) { }
        }

        window.speechSynthesis.cancel();
        setIsSpeaking(false);
        setConnectionStatus(t('initializing') + "...");

        try {
            const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
            stream.getTracks().forEach(track => track.stop());
        } catch (err) {
            setConnectionStatus(t('micBlocked'));
            setLastError(t('micBlocked'));
            return;
        }

        const recognition = new SpeechRecognition();
        recognition.continuous = false;
        recognition.lang = langMap[language] || 'en-US';
        recognition.interimResults = false;

        recognition.onstart = () => {
            setConnectionStatus(t('listening') + "...");
            setLastError(null);
            setIsListening(true);
        };

        recognition.onresult = (event) => {
            const transcript = event.results[0][0].transcript;
            setConnectionStatus(t('processing') + "...");
            setInput(transcript);
            handleSend(transcript);
        };

        recognition.onerror = (event) => {
            setIsListening(false);
            if (event.error === 'no-speech') {
                setConnectionStatus(t('ready'));
                setLastError(t('noSound'));
            } else if (event.error === 'not-allowed') {
                setConnectionStatus(t('micBlocked'));
                setLastError(t('micBlocked'));
            } else {
                setConnectionStatus("Error");
                setLastError(event.error);
            }
        };

        recognition.onend = () => {
            setIsListening(false);
            setConnectionStatus(prev => prev.startsWith(t('processing')) ? t('sending') + "..." : t('ready'));
        };

        recognitionRef.current = recognition;
        try {
            recognition.start();
        } catch (error) {
            setLastError(error.message);
        }
    };

    const toggleListening = () => {
        if (!isSupported) return;
        if (isListening) {
            if (recognitionRef.current) recognitionRef.current.stop();
        } else {
            startListening();
        }
    };

    const toggleMute = () => {
        const newMutedState = !isMuted;
        setIsMuted(newMutedState);
        if (newMutedState) window.speechSynthesis.cancel();
    };

    const messagesEndRef = useRef(null);
    const scrollToBottom = () => {
        messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
    };
    useEffect(scrollToBottom, [messages]);

    const handleSend = async (textOverride = null) => {
        if ('speechSynthesis' in window) window.speechSynthesis.resume();

        const query = textOverride || input;
        if (!query.trim()) return;

        if (!audioEnabledRef.current) enableAudio();

        const userMsg = { type: 'user', text: query };
        setMessages(prev => [...prev, userMsg]);
        setInput('');
        setIsLoading(true);

        try {
            const history = messages
                .filter(m => m.type === 'user' || m.type === 'bot')
                .map(m => ({
                    role: m.type === 'user' ? 'user' : 'model',
                    content: m.text
                }))
                .slice(-10);

            const response = await api.post('/agent/chat', {
                query,
                history,
                language
            });
            const data = response.data;

            const botMsg = { type: 'bot', text: data.response_text };
            setMessages(prev => {
                const newMessages = [...prev, botMsg];
                const newMessageIndex = newMessages.length - 1;
                setTimeout(() => speakMessage(data.response_text, newMessageIndex), 100);
                return newMessages;
            });

            if (data.action === "open_booking_modal" && onAction) {
                onAction(data.action, data.booking_payload);
            }

            if (data.results && data.results.length > 0) {
                setMessages(prev => [...prev, { type: 'results', results: data.results }]);
            }

            if (data.action_required === 'collect_info') {
                setMessages(prev => [...prev, { type: 'date_input' }]);
            }

        } catch (error) {
            setMessages(prev => [...prev, { type: 'bot', text: t('errorConnecting') }]);
        } finally {
            setIsLoading(false);
        }
    };

    const styles = {
        container: {
            position: 'fixed',
            bottom: '24px',
            right: '24px',
            zIndex: 1000,
            display: 'flex',
            flexDirection: 'column',
            alignItems: 'flex-end',
            fontFamily: 'var(--font-body)',
            pointerEvents: 'none' // Allow clicks through container
        },
        toggleButton: {
            width: '64px',
            height: '64px',
            borderRadius: '50%',
            background: 'linear-gradient(135deg, #007bff 0%, #0056b3 100%)',
            color: 'white',
            border: 'none',
            fontSize: '28px',
            cursor: 'pointer',
            boxShadow: '0 8px 16px rgba(0,123,255,0.4)',
            display: 'flex',
            justifyContent: 'center',
            alignItems: 'center',
            transition: 'all 0.3s cubic-bezier(0.4, 0, 0.2, 1)',
            pointerEvents: 'auto', // Re-enable clicks
            ':hover': { transform: 'scale(1.1) rotate(5deg)' }
        },
        chatWindow: {
            width: '380px',
            maxWidth: 'calc(100vw - 48px)', // Prevent overflow on mobile
            height: '600px',
            maxHeight: 'calc(100vh - 120px)', // Leave space for button and margins
            backgroundColor: 'white',
            borderRadius: '24px',
            boxShadow: '0 12px 40px rgba(0,0,0,0.15)',
            marginBottom: '16px',
            display: isOpen ? 'flex' : 'none',
            flexDirection: 'column',
            overflow: 'hidden',
            border: '1px solid rgba(0,0,0,0.08)',
            boxSizing: 'border-box',
            pointerEvents: 'auto', // Re-enable clicks
            animation: 'fadeInUp 0.3s ease-out'
        },
        header: {
            background: 'linear-gradient(135deg, #007bff 0%, #0056b3 100%)',
            color: 'white',
            padding: '16px 20px',
            display: 'flex',
            justifyContent: 'space-between',
            alignItems: 'center',
            boxSizing: 'border-box',
            flexShrink: 0
        },
        messagesArea: {
            flex: 1,
            padding: '20px',
            overflowY: 'auto',
            backgroundColor: '#f8fafc',
            display: 'flex',
            flexDirection: 'column',
            gap: '12px',
            boxSizing: 'border-box',
            scrollbarWidth: 'thin'
        },
        inputArea: {
            padding: '16px 20px',
            borderTop: '1px solid #f1f5f9',
            display: 'flex',
            gap: '12px',
            alignItems: 'center',
            backgroundColor: 'white',
            boxSizing: 'border-box',
            flexShrink: 0
        },
        msgBubble: (isBot) => ({
            maxWidth: '85%',
            padding: '12px 16px',
            borderRadius: isBot ? '20px 20px 20px 4px' : '20px 20px 4px 20px',
            backgroundColor: isBot ? 'white' : '#007bff',
            color: isBot ? '#334155' : 'white',
            border: isBot ? '1px solid #e2e8f0' : 'none',
            boxShadow: '0 2px 4px rgba(0, 0, 0, 0.05)',
            fontSize: '0.92rem',
            lineHeight: '1.5',
            margin: '2px 0',
            boxSizing: 'border-box',
            wordWrap: 'break-word',
            overflowWrap: 'break-word'
        })
    };

    return (
        <div style={styles.container}>
            <div style={styles.chatWindow}>
                <div style={styles.header}>
                    <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                        <div style={{ width: '10px', height: '10px', backgroundColor: '#4ade80', borderRadius: '50%' }}></div>
                        <span style={{ fontWeight: '700' }}>Lucky 🤖</span>
                    </div>
                    <div style={{ display: 'flex', alignItems: 'center', gap: '12px' }}>
                        <button onClick={toggleMute} style={{ background: 'none', border: 'none', color: 'white', cursor: 'pointer', fontSize: '18px' }}>
                            {isMuted ? "🔇" : "🔊"}
                        </button>
                        <button onClick={() => setIsOpen(false)} style={{ background: 'none', border: 'none', color: 'white', cursor: 'pointer', fontSize: '20px', fontWeight: 'bold' }}>&times;</button>
                    </div>
                </div>

                <div style={styles.messagesArea}>
                    {messages.map((msg, idx) => {
                        if (msg.type === 'results') {
                            return (
                                <div key={idx} style={{ width: '100%', display: 'flex', flexDirection: 'column', gap: '8px' }}>
                                    <small style={{ color: '#6b7280', fontWeight: '600' }}>{t('topRecommendations')}:</small>
                                    {msg.results.map(item => (
                                        <div key={item.id} style={{ backgroundColor: 'white', padding: '12px', borderRadius: '12px', border: '1px solid #e5e7eb', boxShadow: '0 2px 4px rgba(0,0,0,0.02)' }}>
                                            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'start' }}>
                                                <div>
                                                    <div style={{ fontWeight: '700', marginBottom: '4px' }}>{item.name || item.hotel_name}</div>
                                                    <div style={{ fontSize: '0.85rem', color: '#6b7280' }}>
                                                        {item.location ? `📍 ${item.location}` : `${item.check_in} - ${item.check_out}`}
                                                    </div>
                                                </div>
                                                <button
                                                    onClick={() => handleSend(`${t('bookNow')} ${item.name || item.hotel_name}`)}
                                                    style={{ backgroundColor: '#007bff', color: 'white', border: 'none', padding: '6px 12px', borderRadius: '8px', fontSize: '0.8rem', fontWeight: '600', cursor: 'pointer' }}
                                                >
                                                    {t('bookNow')}
                                                </button>
                                            </div>
                                        </div>
                                    ))}
                                </div>
                            );
                        }
                        if (msg.type === 'date_input') {
                            return (
                                <div key={idx} style={{ backgroundColor: 'white', padding: '16px', borderRadius: '16px', border: '1px solid #e5e7eb', boxShadow: '0 4px 6px rgba(0,0,0,0.05)' }}>
                                    <div style={{ fontWeight: '700', marginBottom: '12px', fontSize: '0.9rem' }}>{t('selectDates')} 📅</div>
                                    <div style={{ display: 'flex', flexDirection: 'column', gap: '10px' }}>
                                        <div style={{ display: 'flex', gap: '8px' }}>
                                            <div style={{ flex: 1 }}>
                                                <label style={{ fontSize: '0.75rem', color: '#6b7280', display: 'block', marginBottom: '4px' }}>{t('checkIn')}</label>
                                                <input type="date" id={`in-${idx}`} style={{ width: '100%', padding: '8px', borderRadius: '8px', border: '1px solid #d1d5db' }} />
                                            </div>
                                            <div style={{ flex: 1 }}>
                                                <label style={{ fontSize: '0.75rem', color: '#6b7280', display: 'block', marginBottom: '4px' }}>{t('checkOut')}</label>
                                                <input type="date" id={`out-${idx}`} style={{ width: '100%', padding: '8px', borderRadius: '8px', border: '1px solid #d1d5db' }} />
                                            </div>
                                        </div>
                                        <button
                                            onClick={() => {
                                                const start = document.getElementById(`in-${idx}`).value;
                                                const end = document.getElementById(`out-${idx}`).value;
                                                if (start && end) handleSend(`${t('checkIn')}: ${start}, ${t('checkOut')}: ${end}`);
                                            }}
                                            style={{ backgroundColor: '#007bff', color: 'white', border: 'none', padding: '10px', borderRadius: '8px', fontWeight: '700', cursor: 'pointer' }}
                                        >
                                            {t('confirmDates')}
                                        </button>
                                    </div>
                                </div>
                            );
                        }
                        return (
                            <div key={idx} style={{ display: 'flex', justifyContent: msg.type === 'bot' ? 'flex-start' : 'flex-end' }}>
                                <div style={styles.msgBubble(msg.type === 'bot')}>{msg.text}</div>
                            </div>
                        );
                    })}
                    {isLoading && <div style={{ fontSize: '0.8rem', color: '#9ca3af' }}>{t('thinking')}...</div>}
                    <div ref={messagesEndRef} />
                </div>

                <div style={{ padding: '0 16px', backgroundColor: '#f9fafb' }}>
                    <div style={{ display: 'flex', gap: '8px', alignItems: 'center', fontSize: '11px', color: '#9ca3af', paddingBottom: '8px' }}>
                        <span style={{ color: isListening ? '#ef4444' : '#10b981' }}>●</span>
                        {isListening ? t('listening') : connectionStatus}
                        {isSpeaking && <span style={{ color: '#3b82f6' }}>• {t('speaking')}</span>}
                    </div>
                </div>

                <div style={styles.inputArea}>
                    <button
                        onClick={toggleListening}
                        style={{
                            width: '40px', height: '40px', borderRadius: '50%', border: '1px solid #e5e7eb',
                            backgroundColor: isListening ? '#fee2e2' : 'white', cursor: 'pointer',
                            display: 'flex', justifyContent: 'center', alignItems: 'center', fontSize: '20px'
                        }}
                    >
                        {isListening ? '🛑' : '🎤'}
                    </button>
                    <input
                        type="text"
                        value={input}
                        onChange={(e) => setInput(e.target.value)}
                        onKeyPress={(e) => e.key === 'Enter' && handleSend()}
                        placeholder={t('typeOrSpeak') + "..."}
                        style={{ flex: 1, padding: '10px 16px', borderRadius: '24px', border: '1px solid #e5e7eb', outline: 'none' }}
                    />
                    <button onClick={() => handleSend()} style={{ background: 'none', border: 'none', cursor: 'pointer', fontSize: '24px' }}>➤</button>
                </div>
            </div>

            <button
                style={styles.toggleButton}
                onClick={() => {
                    if (!isOpen) enableAudio();
                    setIsOpen(!isOpen);
                }}
            >
                {isOpen ? '💬' : '🤖'}
            </button>
        </div>
    );
};

export default AgentChat;
