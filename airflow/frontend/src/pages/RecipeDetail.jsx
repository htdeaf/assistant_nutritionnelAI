import React, { useState, useEffect } from 'react';
import { useParams, useNavigate, Link } from 'react-router-dom';
import api from '../services/api';

const RecipeDetail = () => {
    const { recipeId } = useParams();
    const [recipe, setRecipe] = useState(null);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState('');
    const navigate = useNavigate();

    useEffect(() => {
        const fetchRecipe = async () => {
            try {
                setLoading(true);
                const response = await api.get(`/recipes/${recipeId}`);
                setRecipe(response.data);
            } catch (err) {
                console.error('Erreur:', err);
                setError('Erreur lors du chargement de la recette');
            } finally {
                setLoading(false);
            }
        };

        if (recipeId) {
            fetchRecipe();
        }
    }, [recipeId]);

    if (loading) {
        return (
            <div className="min-h-screen bg-gray-50 flex items-center justify-center">
                <div className="text-center">
                    <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-indigo-600 mx-auto mb-4"></div>
                    <p className="text-lg text-gray-600">Chargement de la recette...</p>
                </div>
            </div>
        );
    }

    if (error) {
        return (
            <div className="min-h-screen bg-gray-50 flex items-center justify-center p-6">
                <div className="max-w-md w-full bg-white rounded-xl shadow-lg p-8 text-center">
                    <div className="text-6xl mb-4">⚠️</div>
                    <h2 className="text-2xl font-bold text-gray-800 mb-4">Erreur</h2>
                    <p className="text-gray-600 mb-6">{error}</p>
                    <button
                        onClick={() => navigate('/plan')}
                        className="bg-indigo-500 text-white py-2 px-4 rounded-md hover:bg-indigo-600"
                    >
                        Retour au plan
                    </button>
                </div>
            </div>
        );
    }

    if (!recipe) {
        return (
            <div className="min-h-screen bg-gray-50 flex items-center justify-center p-6">
                <div className="text-center">
                    <div className="text-6xl mb-4">🍽️</div>
                    <p className="text-lg text-gray-600">Recette non trouvée</p>
                </div>
            </div>
        );
    }

    return (
        <div className="max-w-4xl mx-auto p-6">
            {/* Header */}
            <div className="mb-6">
                <button
                    onClick={() => navigate('/plan')}
                    className="text-indigo-500 hover:text-indigo-700 mb-4 inline-block"
                >
                    ← Retour au plan
                </button>
                <h1 className="text-4xl font-bold text-gray-800 mb-2">{recipe.title}</h1>
                <div className="flex flex-wrap gap-2 mb-4">
                    {recipe.cuisine_type && (
                        <span className="px-3 py-1 bg-blue-100 text-blue-800 rounded-full text-sm">
                            🍽️ {recipe.cuisine_type}
                        </span>
                    )}
                    {recipe.meal_type && (
                        <span className="px-3 py-1 bg-green-100 text-green-800 rounded-full text-sm">
                            🕐 {recipe.meal_type}
                        </span>
                    )}
                    {recipe.is_vegan && (
                        <span className="px-3 py-1 bg-green-100 text-green-800 rounded-full text-sm">
                            🌱 Vegan
                        </span>
                    )}
                    {recipe.is_gluten_free && (
                        <span className="px-3 py-1 bg-yellow-100 text-yellow-800 rounded-full text-sm">
                            🌾 Sans gluten
                        </span>
                    )}
                </div>
            </div>

            {/* Image */}
            {recipe.image_url_full && (
                <div className="mb-6">
                    <img
                        src={recipe.image_url_full}
                        alt={recipe.title}
                        className="w-full h-64 object-cover rounded-xl shadow-lg"
                    />
                </div>
            )}

            {/* Informations nutritionnelles - Affichées en plein largeur car plus de colonne ingrédients */}
            <div className="bg-white rounded-xl shadow-lg p-6">
                <h2 className="text-2xl font-bold text-gray-800 mb-4">📊 Informations Nutritionnelles</h2>
                <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
                    <div className="text-center p-4 bg-orange-50 rounded-lg">
                        <div className="text-2xl font-bold text-orange-600">{recipe.calories.toFixed(0)}</div>
                        <div className="text-sm text-gray-600">Calories</div>
                    </div>
                    <div className="text-center p-4 bg-blue-50 rounded-lg">
                        <div className="text-2xl font-bold text-blue-600">{recipe.protein.toFixed(1)}g</div>
                        <div className="text-sm text-gray-600">Protéines</div>
                    </div>
                    <div className="text-center p-4 bg-yellow-50 rounded-lg">
                        <div className="text-2xl font-bold text-yellow-600">{recipe.fat.toFixed(1)}g</div>
                        <div className="text-sm text-gray-600">Lipides</div>
                    </div>
                    <div className="text-center p-4 bg-purple-50 rounded-lg">
                        <div className="text-2xl font-bold text-purple-600">{recipe.carbs.toFixed(1)}g</div>
                        <div className="text-sm text-gray-600">Glucides</div>
                    </div>
                    <div className="text-center p-4 bg-green-50 rounded-lg">
                        <div className="text-2xl font-bold text-green-600">{recipe.fiber.toFixed(1)}g</div>
                        <div className="text-sm text-gray-600">Fibres</div>
                    </div>
                    <div className="text-center p-4 bg-red-50 rounded-lg">
                        <div className="text-2xl font-bold text-red-600">{recipe.sugar.toFixed(1)}g</div>
                        <div className="text-sm text-gray-600">Sucres</div>
                    </div>
                    <div className="text-center p-4 bg-indigo-50 rounded-lg col-span-2">
                        <div className="text-2xl font-bold text-indigo-600">{recipe.sodium.toFixed(1)}mg</div>
                        <div className="text-sm text-gray-600">Sodium</div>
                    </div>
                </div>
            </div>

            {/* Instructions */}
            {recipe.instructions && (
                <div className="mt-6 bg-white rounded-xl shadow-lg p-6">
                    <h2 className="text-2xl font-bold text-gray-800 mb-4">👨‍🍳 Instructions</h2>
                    <div className="text-gray-700">
                        {recipe.instructions.startsWith('http') ? (
                            <a
                                href={recipe.instructions}
                                target="_blank"
                                rel="noopener noreferrer"
                                className="text-indigo-500 hover:text-indigo-700 underline"
                            >
                                Voir les instructions complètes →
                            </a>
                        ) : (
                            <p className="whitespace-pre-line">{recipe.instructions}</p>
                        )}
                    </div>
                </div>
            )}

            {/* Actions */}
            <div className="mt-8 flex gap-4 justify-center">
                <Link
                    to={`/feedback?recipe_id=${recipe.id}`}
                    className="bg-indigo-500 text-white py-2 px-6 rounded-md hover:bg-indigo-600 transition"
                >
                    👍 Donner un Feedback
                </Link>
                <button
                    onClick={() => navigate('/plan')}
                    className="bg-gray-500 text-white py-2 px-6 rounded-md hover:bg-gray-600 transition"
                >
                    Retour au plan
                </button>
            </div>
        </div>
    );
};

export default RecipeDetail;