import React, { useState, useContext } from 'react';
import { useNavigate, Link } from 'react-router-dom';
import { AuthContext } from '../context/AuthContext';
import { useLanguage } from '../context/LanguageContext';
import Input from '../components/ui/Input';
import Button from '../components/ui/Button';

const Login = () => {
    const { t } = useLanguage();
    const [email, setEmail] = useState('');
    const [password, setPassword] = useState('');
    const { login } = useContext(AuthContext);
    const navigate = useNavigate();

    const handleSubmit = async (e) => {
        e.preventDefault();
        try {
            await login(email, password);
            navigate('/');
        } catch (error) {
            let message = t('loginFailed');
            if (error.response?.data?.detail) {
                if (Array.isArray(error.response.data.detail)) {
                    message = error.response.data.detail.map(e => e.msg).join('\n');
                } else {
                    message = error.response.data.detail;
                }
            } else if (error.message) {
                message = error.message;
            }
            alert(message);
        }
    };

    return (
        <div className="container" style={{ display: 'flex', justifyContent: 'center', alignItems: 'center', minHeight: '80vh' }}>
            <div className="card shadow-hover" style={{ maxWidth: '450px', width: '100%', padding: '2.5rem', borderRadius: '20px' }}>
                <h2 className="gradient-text mb-4" style={{ fontSize: '2.5rem', fontWeight: '800', textAlign: 'center' }}>{t('loginTitle')}</h2>
                <form onSubmit={handleSubmit} style={{ display: 'flex', flexDirection: 'column', gap: '1.2rem' }}>
                    <Input
                        label={t('email')}
                        type="email"
                        value={email}
                        onChange={(e) => setEmail(e.target.value)}
                        required
                        style={{ borderRadius: '10px' }}
                    />
                    <Input
                        label={t('password')}
                        type="password"
                        value={password}
                        onChange={(e) => setPassword(e.target.value)}
                        required
                        style={{ borderRadius: '10px' }}
                    />
                    <Button type="submit" style={{ marginTop: '1rem', padding: '0.8rem', borderRadius: '12px', fontWeight: '600' }}>
                        {t('loginTitle')}
                    </Button>
                </form>
                <div style={{ marginTop: '1.5rem', textAlign: 'center' }}>
                    <Link to="/register" style={{ color: '#007bff', textDecoration: 'none', fontSize: '0.9rem', fontWeight: '500' }}>
                        {t('dontHaveAccount')}
                    </Link>
                </div>
            </div>
        </div>
    );
};

export default Login;
