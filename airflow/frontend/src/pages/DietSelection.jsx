import React, { useState, useEffect } from 'react';
import api from '../services/api';
import { useNavigate } from 'react-router-dom';

const DietSelection = () => {
  const [loading, setLoading] = useState(false);
  const [dietResult, setDietResult] = useState(null);
  const [error, setError] = useState('');
  const navigate = useNavigate();

  useEffect(() => {
    const classifyDiet = async () => {
      setLoading(true);
      setError('');
      
      try {
        const response = await api.post('/diet/classify');
        setDietResult(response.data);
      } catch (err) {
        setError(err.response?.data?.detail || 'Erreur lors de la classification du régime.');
      } finally {
        setLoading(false);
      }
    };

    classifyDiet();
  }, []);

  const handleContinue = () => {
    navigate('/recommendation');
  };

  if (loading) {
    return (
      <div className="min-h-screen bg-gradient-to-br from-green-50 to-blue-50 flex items-center justify-center">
        <div className="text-center">
          <div className="animate-spin rounded-full h-16 w-16 border-b-2 border-green-600 mx-auto mb-4"></div>
          <p className="text-xl text-gray-700">Analyse de votre profil en cours...</p>
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center p-6">
        <div className="max-w-md w-full bg-white rounded-xl shadow-lg p-8 text-center">
          <div className="text-red-500 text-5xl mb-4">⚠️</div>
          <h2 className="text-2xl font-bold text-red-700 mb-4">Erreur</h2>
          <p className="text-gray-600 mb-6">{error}</p>
          <button
            onClick={() => navigate('/profile')}
            className="bg-blue-500 text-white px-6 py-2 rounded-lg hover:bg-blue-600"
          >
            Retour au Profil
          </button>
        </div>
      </div>
    );
  }

  if (!dietResult) return null;

  const dietInfo = {
    'low-carb': {
      name: 'Low-Carb',
      description: 'Régime pauvre en glucides, idéal pour la perte de poids et le contrôle de la glycémie.',
      icon: '🥑',
      color: 'from-green-400 to-green-600'
    },
    'high-protein': {
      name: 'High-Protein',
      description: 'Régime riche en protéines, parfait pour la prise de masse et la récupération musculaire.',
      icon: '🥩',
      color: 'from-red-400 to-red-600'
    },
    'mediterranean': {
      name: 'Méditerranéen',
      description: 'Régime équilibré basé sur les habitudes alimentaires méditerranéennes, excellent pour la santé cardiovasculaire.',
      icon: '🫒',
      color: 'from-yellow-400 to-yellow-600'
    },
    'vegan': {
      name: 'Végétalien',
      description: 'Régime 100% végétal, riche en fibres et en antioxydants.',
      icon: '🌱',
      color: 'from-emerald-400 to-emerald-600'
    },
    'keto': {
      name: 'Cétogène',
      description: 'Régime très pauvre en glucides et riche en lipides, pour une perte de poids rapide.',
      icon: '🧈',
      color: 'from-purple-400 to-purple-600'
    },
    'diabetic-friendly': {
      name: 'Diabétique-Friendly',
      description: 'Régime adapté pour le contrôle de la glycémie, avec des glucides à index glycémique bas.',
      icon: '🩺',
      color: 'from-blue-400 to-blue-600'
    }
  };

  const selectedDiet = dietInfo[dietResult.diet_type] || dietInfo['mediterranean'];

  return (
    <div className="min-h-screen bg-gradient-to-br from-green-50 to-blue-50 py-12 px-6">
      <div className="max-w-3xl mx-auto">
        <div className="text-center mb-8">
          <h1 className="text-4xl font-extrabold text-gray-800 mb-4">
            🎯 Régime Recommandé pour Vous
          </h1>
          <p className="text-lg text-gray-600">
            Notre IA a analysé votre profil et vos analyses médicales
          </p>
        </div>

        <div className={`bg-gradient-to-r ${selectedDiet.color} rounded-2xl shadow-2xl p-8 mb-8 text-white`}>
          <div className="text-center">
            <div className="text-8xl mb-4">{selectedDiet.icon}</div>
            <h2 className="text-4xl font-bold mb-4">{selectedDiet.name}</h2>
            <p className="text-xl mb-6 opacity-90">{selectedDiet.description}</p>
          </div>
        </div>

        {dietResult.explanation && (
          <div className="bg-white rounded-xl shadow-lg p-6 mb-8">
            <h3 className="text-2xl font-bold text-gray-800 mb-4">💡 Pourquoi ce régime ?</h3>
            <p className="text-gray-700 leading-relaxed">{dietResult.explanation}</p>
          </div>
        )}

        {dietResult.factors && (
          <div className="bg-white rounded-xl shadow-lg p-6 mb-8">
            <h3 className="text-2xl font-bold text-gray-800 mb-4">📊 Facteurs pris en compte</h3>
            <ul className="space-y-2">
              {dietResult.factors.map((factor, index) => (
                <li key={index} className="flex items-start">
                  <span className="text-green-500 mr-2">✓</span>
                  <span className="text-gray-700">{factor}</span>
                </li>
              ))}
            </ul>
          </div>
        )}

        <div className="flex gap-4 justify-center">
          <button
            onClick={() => navigate('/profile')}
            className="bg-gray-500 text-white px-8 py-3 rounded-lg hover:bg-gray-600 transition font-semibold"
          >
            Modifier mon Profil
          </button>
          <button
            onClick={handleContinue}
            className="bg-gradient-to-r from-green-500 to-blue-500 text-white px-8 py-3 rounded-lg hover:from-green-600 hover:to-blue-600 transition font-semibold shadow-lg"
          >
            Générer mon Plan Alimentaire →
          </button>
        </div>
      </div>
    </div>
  );
};

export default DietSelection;

