import React from 'react';

const Button = ({ children, onClick, type = 'button', variant = 'primary', ...props }) => {
    return (
        <button className={`btn btn-${variant}`} type={type} onClick={onClick} {...props}>
            {children}
        </button>
    );
};

export default Button;
