import React from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { isAuthenticated, logout } from '../services/auth';

const Navbar = () => {
    const navigate = useNavigate();

    const handleLogout = () => {
        logout();
        navigate('/login');
    };

    return (
        <nav className="bg-white shadow-md p-4 sticky top-0 z-10">
            <div className="max-w-7xl mx-auto flex justify-between items-center">
                <Link to="/" className="text-2xl font-bold text-indigo-600">
                    Nutri-IA
                </Link>
                <div className="flex space-x-4">
                    {isAuthenticated ? (
                        <>
                            <Link to="/profile" className="text-gray-600 hover:text-indigo-600 transition">Profil</Link>
                            <Link to="/tdee" className="text-gray-600 hover:text-indigo-600 transition">TDEE</Link>
                            <Link to="/diet-selection" className="text-gray-600 hover:text-indigo-600 transition">Régime</Link>
                            <Link to="/recommendation" className="text-gray-600 hover:text-indigo-600 transition">Plan</Link>
                            <Link to="/history" className="text-gray-600 hover:text-indigo-600 transition">Historique</Link>
                            <button onClick={handleLogout} className="text-red-500 hover:text-red-700 transition font-medium">
                                Déconnexion
                            </button>
                        </>
                    ) : (
                        <>
                            <Link to="/login" className="text-gray-600 hover:text-indigo-600 transition">Connexion</Link>
                            <Link to="/register" className="text-green-500 hover:text-green-600 transition font-medium">Inscription</Link>
                        </>
                    )}
                </div>
            </div>
        </nav>
    );
};

export default Navbar;