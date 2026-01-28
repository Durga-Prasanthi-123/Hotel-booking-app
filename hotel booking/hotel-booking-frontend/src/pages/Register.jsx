import React, { useState, useContext } from 'react';
import { useNavigate } from 'react-router-dom';
import { AuthContext } from '../context/AuthContext';
import Input from '../components/ui/Input';
import Button from '../components/ui/Button';

const Register = () => {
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
            alert('Registration successful! Please login.');
            navigate('/login');
        } catch (error) {
            console.error('Registration error:', error);
            let message = 'Registration failed';
            
            if (error.response?.data?.detail) {
                if (Array.isArray(error.response.data.detail)) {
                    // Handle Pydantic validation errors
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
        <div className="card" style={{ maxWidth: '500px', margin: '0 auto' }}>
            <h2>Register</h2>
            {error && (
                <div style={{ 
                    padding: '10px', 
                    marginBottom: '15px', 
                    backgroundColor: '#fee', 
                    border: '1px solid #fcc',
                    borderRadius: '4px',
                    color: '#c00',
                    whiteSpace: 'pre-line'
                }}>
                    {error}
                </div>
            )}
            <form onSubmit={handleSubmit}>
                <Input
                    label="Username"
                    value={username}
                    onChange={(e) => setUsername(e.target.value)}
                    required
                />
                <small style={{ display: 'block', marginTop: '-10px', marginBottom: '10px', color: '#666' }}>
                    3-50 characters, alphanumeric and underscores only
                </small>
                
                <Input
                    label="Email"
                    type="email"
                    value={email}
                    onChange={(e) => setEmail(e.target.value)}
                    required
                />
                
                <Input
                    label="Password"
                    type="password"
                    value={password}
                    onChange={(e) => setPassword(e.target.value)}
                    required
                />
                <small style={{ display: 'block', marginTop: '-10px', marginBottom: '15px', color: '#666' }}>
                    Must be at least 8 characters and include:<br/>
                    • One uppercase letter<br/>
                    • One lowercase letter<br/>
                    • One digit<br/>
                    • One special character (!@#$%^&*(),.?":&#123;&#125;|&lt;&gt;)
                </small>
                
                <Button type="submit">Register</Button>
            </form>
        </div>
    );
};

export default Register;
