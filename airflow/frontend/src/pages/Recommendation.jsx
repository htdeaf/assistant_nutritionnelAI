import React, { useState, useEffect } from 'react';
import api from '../services/api';
import { useNavigate } from 'react-router-dom';

const Recommendation = () => {
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const navigate = useNavigate();

  const handleGeneratePlan = async () => {
    setLoading(true);
    setError('');

    try {
      // Navigate to plan page - the plan component will generate the plan using user's profile data
      navigate('/plan');
    } catch (err) {
      setError('Erreur lors de la navigation vers le plan.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-indigo-50 to-purple-50 flex items-center justify-center p-6">
      <div className="max-w-2xl w-full bg-white rounded-xl shadow-2xl p-8 text-center">
        <h1 className="text-4xl font-extrabold text-indigo-700 mb-6">
          🤖 Génération de Plan Alimentaire IA
        </h1>
        
        <p className="text-lg text-gray-600 mb-8">
          Notre intelligence artificielle va analyser votre profil, vos objectifs et vos contraintes 
          pour créer un plan alimentaire personnalisé adapté à vos besoins.
        </p>

        {error && (
          <div className="bg-red-100 border border-red-400 text-red-700 px-4 py-3 rounded mb-6">
            {error}
          </div>
        )}

        <div className="space-y-4 mb-8">
          <div className="bg-indigo-50 p-4 rounded-lg">
            <h3 className="font-semibold text-indigo-800 mb-2">✨ Ce que l'IA va faire :</h3>
            <ul className="text-left text-gray-700 space-y-1">
              <li>• Analyser votre profil physique et vos objectifs</li>
              <li>• Prendre en compte vos contraintes alimentaires</li>
              <li>• Appliquer les règles de santé (diabète, cholestérol, etc.)</li>
              <li>• Recommander des recettes adaptées à vos goûts</li>
              <li>• Optimiser les macros nutritionnels pour chaque repas</li>
            </ul>
          </div>
        </div>

        <button
          onClick={handleGeneratePlan}
          disabled={loading}
          className="w-full bg-gradient-to-r from-indigo-600 to-purple-600 text-white py-4 px-6 rounded-lg hover:from-indigo-700 hover:to-purple-700 transition duration-300 transform hover:scale-105 disabled:opacity-50 disabled:cursor-not-allowed font-bold text-lg"
        >
          {loading ? '🔄 Génération en cours...' : '🚀 Générer mon Plan Alimentaire'}
        </button>

        <p className="mt-6 text-sm text-gray-500">
          Le processus peut prendre quelques secondes. Veuillez patienter...
        </p>
      </div>
    </div>
  );
};

export default Recommendation;

