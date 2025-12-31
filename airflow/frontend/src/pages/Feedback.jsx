import React, { useState } from 'react';
import { useNavigate, useLocation } from 'react-router-dom';
import api from '../services/api';

const Feedback = () => {
    const [selectedFeedback, setSelectedFeedback] = useState(null);
    const [comment, setComment] = useState('');
    const [loading, setLoading] = useState(false);
    const [error, setError] = useState('');
    const [success, setSuccess] = useState('');
    const navigate = useNavigate();
    const location = useLocation();

    // Get recipe_id from query params or state
    const queryParams = new URLSearchParams(location.search);
    const recipeId = queryParams.get('recipe_id');

    const feedbackOptions = [
        { type: 'like', emoji: '👍', label: 'J\'aime' },
        { type: 'neutral', emoji: '😐', label: 'Neutre' },
        { type: 'dislike', emoji: '👎', label: 'Je n\'aime pas' }
    ];

    const handleSubmit = async () => {
        if (!selectedFeedback) {
            setError('Veuillez sélectionner un feedback.');
            return;
        }
        if (!recipeId) {
            setError('Recette non spécifiée.');
            return;
        }

        setLoading(true);
        setError('');
        setSuccess('');

        try {
            await api.post('/feedback/', {
                recipe_id: parseInt(recipeId),
                feedback_type: selectedFeedback,
                comment: comment || null
            });
            setSuccess('Feedback enregistré avec succès !');
            setTimeout(() => navigate('/plan'), 2000);
        } catch (err) {
            console.error('Erreur:', err);
            setError('Erreur lors de l\'enregistrement du feedback.');
        } finally {
            setLoading(false);
        }
    };

    return (
        <div className="min-h-screen bg-gray-50 flex items-center justify-center p-6">
            <div className="max-w-md w-full bg-white rounded-xl shadow-lg p-8">
                <h1 className="text-2xl font-bold text-gray-800 mb-6 text-center">
                    Donner un Feedback
                </h1>

                <div className="mb-6">
                    <p className="text-gray-600 mb-4 text-center">
                        Comment avez-vous trouvé cette recette ?
                    </p>

                    <div className="flex justify-center space-x-4 mb-6">
                        {feedbackOptions.map((option) => (
                            <button
                                key={option.type}
                                onClick={() => setSelectedFeedback(option.type)}
                                className={`flex flex-col items-center p-4 rounded-lg border-2 transition ${
                                    selectedFeedback === option.type
                                        ? 'border-indigo-500 bg-indigo-50'
                                        : 'border-gray-200 hover:border-gray-300'
                                }`}
                            >
                                <span className="text-3xl mb-2">{option.emoji}</span>
                                <span className="text-sm font-medium">{option.label}</span>
                            </button>
                        ))}
                    </div>

                    <div className="mb-6">
                        <label className="block text-sm font-medium text-gray-700 mb-2">
                            Commentaire (optionnel)
                        </label>
                        <textarea
                            value={comment}
                            onChange={(e) => setComment(e.target.value)}
                            className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-indigo-500"
                            rows="3"
                            placeholder="Ajoutez un commentaire..."
                        />
                    </div>

                    {error && (
                        <div className="mb-4 p-3 bg-red-100 border border-red-400 text-red-700 rounded">
                            {error}
                        </div>
                    )}

                    {success && (
                        <div className="mb-4 p-3 bg-green-100 border border-green-400 text-green-700 rounded">
                            {success}
                        </div>
                    )}

                    <div className="flex space-x-3">
                        <button
                            onClick={() => navigate('/plan')}
                            className="flex-1 bg-gray-500 text-white py-2 px-4 rounded-md hover:bg-gray-600 transition"
                        >
                            Annuler
                        </button>
                        <button
                            onClick={handleSubmit}
                            disabled={loading}
                            className="flex-1 bg-indigo-500 text-white py-2 px-4 rounded-md hover:bg-indigo-600 transition disabled:opacity-50"
                        >
                            {loading ? 'Enregistrement...' : 'Envoyer'}
                        </button>
                    </div>
                </div>
            </div>
        </div>
    );
};

export default Feedback;