import React from 'react';
import { Link } from 'react-router-dom';

const Home = () => {
  return (
    <div className="min-h-screen bg-gray-50 flex flex-col items-center justify-center p-6">
      <header className="text-center mb-10">
        <h1 className="text-6xl font-extrabold text-indigo-700 leading-tight">
          Assistant Nutritionnel IA
        </h1>
        <p className="mt-4 text-2xl text-gray-600">
          Votre guide personnalisé vers une alimentation saine et des objectifs atteints.
        </p>
      </header>
      
      <section className="flex space-x-6">
        <Link to="/register" className="bg-green-500 hover:bg-green-600 text-white font-bold py-3 px-6 rounded-lg shadow-lg transition duration-300 transform hover:scale-105">
          Créer un Compte
        </Link>
        <Link to="/login" className="bg-indigo-500 hover:bg-indigo-600 text-white font-bold py-3 px-6 rounded-lg shadow-lg transition duration-300 transform hover:scale-105">
          Se Connecter
        </Link>
      </section>

      <footer className="mt-20 text-gray-400 text-sm">
        <p>© 2024 Assistant Nutritionnel. Propulsé par FastAPI & IA.</p>
      </footer>
    </div>
  );
};

export default Home;