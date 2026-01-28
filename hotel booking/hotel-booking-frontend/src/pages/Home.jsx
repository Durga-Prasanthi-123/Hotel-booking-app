import React from 'react';
import { Link } from 'react-router-dom';

const Home = () => {
    return (
        <div style={{ textAlign: 'center', padding: '2rem' }}>
            <h1>Welcome to HotelBooking</h1>
            <p>Find your perfect stay.</p>
            <div style={{ marginTop: '2rem' }}>
                <Link to="/hotels" className="btn btn-primary">Browse Hotels</Link>
            </div>
        </div>
    );
};

export default Home;
