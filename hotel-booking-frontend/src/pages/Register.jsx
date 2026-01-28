import React, { useState, useContext } from 'react';
import { useNavigate, Link } from 'react-router-dom';
import { AuthContext } from '../context/AuthContext';
import { useLanguage } from '../context/LanguageContext';
import Input from '../components/ui/Input';
import Button from '../components/ui/Button';

const Register = () => {
    const { t } = useLanguage();
    const [username, setUsername] = useState('');
    const [email, setEmail] = useState('');
    const [password, setPassword] = useState('');
    const [error, setError] = useState('');
    const { register } = useContext(AuthContext);
    const navigate = useNavigate();

    const handleSubmit = async (e) => {
        e.preventDefault();
        setError('');
        try {
            await register(username, email, password);
            alert(t('regSuccess'));
            navigate('/login');
        } catch (error) {
            console.error('Registration error:', error);
            let message = t('registrationFailed');

            if (error.response?.data?.detail) {
                if (Array.isArray(error.response.data.detail)) {
                    message = error.response.data.detail.map(err => {
                        const field = err.loc ? err.loc[err.loc.length - 1] : 'Field';
                        return `${field}: ${err.msg}`;
                    }).join('\n');
                } else {
                    message = error.response.data.detail;
                }
            } else if (error.message) {
                message = error.message;
            }

            setError(message);
        }
    };

    return (
        <div className="container" style={{ display: 'flex', justifyContent: 'center', alignItems: 'center', minHeight: '90vh' }}>
            <div className="card shadow-hover" style={{ maxWidth: '550px', width: '100%', padding: '2.5rem', borderRadius: '20px' }}>
                <h2 className="gradient-text mb-4" style={{ fontSize: '2.5rem', fontWeight: '800', textAlign: 'center' }}>{t('registerTitle')}</h2>

                {error && (
                    <div style={{
                        padding: '1rem',
                        marginBottom: '1.5rem',
                        backgroundColor: '#fff5f5',
                        border: '1px solid #feb2b2',
                        borderRadius: '12px',
                        color: '#c53030',
                        fontSize: '0.9rem',
                        whiteSpace: 'pre-line',
                        fontWeight: '500'
                    }}>
                        ❌ {error}
                    </div>
                )}

                <form onSubmit={handleSubmit} style={{ display: 'flex', flexDirection: 'column', gap: '1.2rem' }}>
                    <div style={{ marginBottom: '0.5rem' }}>
                        <Input
                            label={t('username')}
                            value={username}
                            onChange={(e) => setUsername(e.target.value)}
                            required
                            style={{ borderRadius: '10px' }}
                        />
                        <small style={{ color: '#9ca3af', fontSize: '0.8rem', marginTop: '4px', display: 'block' }}>
                            {t('usernameHint') || '3-50 characters, alphanumeric and underscores only'}
                        </small>
                    </div>

                    <Input
                        label={t('email')}
                        type="email"
                        value={email}
                        onChange={(e) => setEmail(e.target.value)}
                        required
                        style={{ borderRadius: '10px' }}
                    />

                    <div style={{ marginBottom: '0.5rem' }}>
                        <Input
                            label={t('password')}
                            type="password"
                            value={password}
                            onChange={(e) => setPassword(e.target.value)}
                            required
                            style={{ borderRadius: '10px' }}
                        />
                        <small style={{ color: '#9ca3af', fontSize: '0.8rem', marginTop: '4px', display: 'block', lineHeight: '1.4' }}>
                            {t('passwordHint') || 'Min 8 chars: 1 uppercase, 1 lowercase, 1 digit, 1 special char'}
                        </small>
                    </div>

                    <Button type="submit" style={{ marginTop: '1rem', padding: '0.8rem', borderRadius: '12px', fontWeight: '600' }}>
                        {t('registerTitle')}
                    </Button>
                </form>

                <div style={{ marginTop: '1.5rem', textAlign: 'center' }}>
                    <Link to="/login" style={{ color: '#007bff', textDecoration: 'none', fontSize: '0.9rem', fontWeight: '500' }}>
                        {t('alreadyHaveAccount')}
                    </Link>
                </div>
            </div>
        </div>
    );
};

export default Register;
