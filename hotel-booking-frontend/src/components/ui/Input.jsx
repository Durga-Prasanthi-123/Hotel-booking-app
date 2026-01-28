import React from 'react';

const Input = ({ label, type = 'text', value, onChange, ...props }) => {
    return (
        <div className="form-group">
            {label && <label className="form-label">{label}</label>}
            <input
                className="form-control"
                type={type}
                value={value}
                onChange={onChange}
                {...props}
            />
        </div>
    );
};

export default Input;
