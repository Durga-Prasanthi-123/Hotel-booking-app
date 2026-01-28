import React, { useState, useEffect, useContext } from 'react';
import api from '../services/api';
import { AuthContext } from '../context/AuthContext';
import Button from '../components/ui/Button';

const Profile = () => {
    const { user: authUser } = useContext(AuthContext);
    const [profile, setProfile] = useState(null);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState(null);
    const [isEditing, setIsEditing] = useState(false);
    const [formData, setFormData] = useState({
        username: '',
        email: ''
    });
    const [successMessage, setSuccessMessage] = useState('');

    useEffect(() => {
        const fetchProfile = async () => {
            try {
                const response = await api.get('/users/me');
                setProfile(response.data);
                setFormData({
                    username: response.data.username,
                    email: response.data.email
                });
            } catch (err) {
                console.error('Failed to fetch profile', err);
                setError('Failed to load profile.');
            } finally {
                setLoading(false);
            }
        };

        fetchProfile();
    }, []);

    const handleChange = (e) => {
        setFormData({
            ...formData,
            [e.target.name]: e.target.value
        });
    };

    const handleSubmit = async (e) => {
        e.preventDefault();
        setError(null);
        setSuccessMessage('');
        try {
            const response = await api.put('/users/me', {
                username: formData.username
            });
            setProfile(response.data);
            setIsEditing(false);
            setSuccessMessage('Profile updated successfully!');
        } catch (err) {
            console.error('Failed to update profile', err);
            setError(err.response?.data?.detail || 'Failed to update profile.');
        }
    };

    if (loading) return <div>Loading profile...</div>;
    if (error) return <div style={{ color: 'red' }}>{error}</div>;

    return (
        <div style={{ maxWidth: '600px', margin: '2rem auto', padding: '1rem', border: '1px solid #ddd', borderRadius: '8px' }}>
            <h2>My Profile</h2>
            {successMessage && <div style={{ color: 'green', marginBottom: '1rem' }}>{successMessage}</div>}

            {!isEditing ? (
                <div>
                    <p><strong>Username:</strong> {profile.username}</p>
                    <p><strong>Email:</strong> {profile.email}</p>
                    <p><strong>Member Since:</strong> {new Date(profile.created_at).toLocaleDateString()}</p>
                    <Button onClick={() => setIsEditing(true)}>Edit Profile</Button>
                </div>
            ) : (
                <form onSubmit={handleSubmit}>
                    <div style={{ marginBottom: '1rem' }}>
                        <label style={{ display: 'block', marginBottom: '0.5rem' }}>Username</label>
                        <input
                            type="text"
                            name="username"
                            value={formData.username}
                            onChange={handleChange}
                            style={{ width: '100%', padding: '0.5rem' }}
                            required
                        />
                    </div>
                    <div style={{ marginBottom: '1rem' }}>
                        <label style={{ display: 'block', marginBottom: '0.5rem' }}>Email</label>
                        <input
                            type="email"
                            name="email"
                            value={formData.email}
                            disabled
                            style={{ width: '100%', padding: '0.5rem', backgroundColor: '#f0f0f0' }}
                        />
                        <small style={{ color: '#666' }}>Email cannot be changed.</small>
                    </div>
                    <div style={{ display: 'flex', gap: '1rem' }}>
                        <Button type="submit">Save Changes</Button>
                        <Button type="button" onClick={() => setIsEditing(false)} style={{ backgroundColor: '#ccc', color: 'black' }}>Cancel</Button>
                    </div>
                </form>
            )}
        </div>
    );
};

export default Profile;
