import React, { useState, useEffect } from 'react';
import api from '../services/api';
import RecipeCard from '../components/RecipeCard';
import { Link, useNavigate } from 'react-router-dom';

const Plan = () => {
    const [plan, setPlan] = useState(null);
    const [loading, setLoading] = useState(false);
    const [error, setError] = useState('');
    const navigate = useNavigate();

    const fetchPlan = async () => {
        try {
            setLoading(true);
            const response = await api.post('/meal_plan/generate');
            setPlan(response.data);
        } catch (err) {
            console.error('API Error:', err);
            if (err.response?.status === 400) {
                if (err.response?.data?.detail?.includes('TDEE')) {
                    // Redirect to TDEE calculation if not done
                    navigate('/tdee');
                    return;
                } else if (err.response?.data?.detail?.includes('Profil')) {
                    // Redirect to profile completion if not done
                    navigate('/profile');
                    return;
                }
            } else if (err.response?.status === 404 && err.response?.data?.detail?.includes('Profil')) {
                // Profile not found
                navigate('/profile');
                return;
            }
            setError('Impossible de générer le plan. Veuillez vérifier votre profil et votre TDEE.');
        } finally {
            setLoading(false);
        }
    };

    useEffect(() => {
        fetchPlan();
    }, [navigate]);


    if (loading) return (
        <div className="min-h-screen bg-gray-50 flex items-center justify-center p-6">
            <div className="text-center">
                <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-indigo-600 mx-auto mb-4"></div>
                <p className="text-lg text-gray-600">Chargement et génération du plan IA...</p>
                <p className="text-sm text-gray-500 mt-2">Analyse de votre profil et calcul des recommandations personnalisées</p>
            </div>
        </div>
    );

    if (error) return (
        <div className="min-h-screen bg-gray-50 flex items-center justify-center p-6">
            <div className="max-w-md w-full bg-white rounded-xl shadow-lg p-8 text-center">
                <div className="text-6xl mb-4">⚠️</div>
                <h2 className="text-2xl font-bold text-gray-800 mb-4">Configuration Requise</h2>
                <p className="text-gray-600 mb-6">{error}</p>
                <div className="space-y-3">
                    <Link
                        to="/profile"
                        className="block w-full bg-indigo-500 text-white py-2 px-4 rounded-md hover:bg-indigo-600 transition"
                    >
                        Compléter mon profil
                    </Link>
                    <Link
                        to="/tdee"
                        className="block w-full bg-green-500 text-white py-2 px-4 rounded-md hover:bg-green-600 transition"
                    >
                        Calculer mon TDEE
                    </Link>
                </div>
            </div>
        </div>
    );

    if (!plan) return (
        <div className="min-h-screen bg-gray-50 flex items-center justify-center p-6">
            <div className="text-center">
                <div className="text-6xl mb-4">📋</div>
                <p className="text-lg text-gray-600">Plan non disponible. Veuillez réessayer plus tard.</p>
            </div>
        </div>
    );

    return (
        <div className="max-w-6xl mx-auto p-6">
            <div className="bg-blue-50 border border-blue-200 rounded-lg p-4 mb-6">
                <h2 className="text-lg font-semibold text-blue-800 mb-2">📋 Processus de génération du plan</h2>
                <p className="text-sm text-blue-700">
                    Votre plan est généré automatiquement en analysant votre profil, vos données médicales et vos objectifs nutritionnels.
                    Le système utilise l'IA pour créer des recommandations personnalisées adaptées à vos besoins.
                </p>
            </div>

            <h1 className="text-4xl font-extrabold text-green-600 mb-4">
                🥗 Votre Plan Alimentaire Quotidien
            </h1>

            {/* Affichage des Macros Cibles */}
            <div className="mb-6 p-6 bg-blue-50 rounded-lg border border-blue-200">
                <h2 className="text-2xl font-bold text-blue-800 mb-4">🎯 Objectifs Nutritionnels</h2>
                <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
                    <div className="text-center">
                        <div className="text-3xl font-bold text-blue-600">{plan.tdee_adjusted?.toFixed(0) || 'N/A'}</div>
                        <div className="text-sm text-gray-600">Calories/jour</div>
                    </div>
                    <div className="text-center">
                        <div className="text-3xl font-bold text-green-600">{plan.target_macros?.protein_g?.toFixed(0) || 'N/A'}</div>
                        <div className="text-sm text-gray-600">Protéines (g)</div>
                    </div>
                    <div className="text-center">
                        <div className="text-3xl font-bold text-yellow-600">{plan.target_macros?.fat_g?.toFixed(0) || 'N/A'}</div>
                        <div className="text-sm text-gray-600">Lipides (g)</div>
                    </div>
                    <div className="text-center">
                        <div className="text-3xl font-bold text-purple-600">{plan.target_macros?.carbs_g?.toFixed(0) || 'N/A'}</div>
                        <div className="text-sm text-gray-600">Glucides (g)</div>
                    </div>
                </div>
            </div>

            {/* Affichage des repas */}
            <div className="mb-6">
                <h2 className="text-2xl font-bold text-gray-800 mb-4">🍽️ Repas Recommandés</h2>
                <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
                    {plan.meals?.map((meal, index) => (
                        <div key={index} className="col-span-1">
                            <h3 className="text-xl font-bold mb-3 capitalize">
                                {meal.meal_type === 'breakfast' ? '🍳 Petit Déjeuner' :
                                 meal.meal_type === 'lunch' ? '🍽️ Déjeuner' :
                                 '🍴 Dîner'}
                            </h3>
                            <RecipeCard
                                recipe={{
                                    id: meal.recipe_id,
                                    title: meal.recipe_title,
                                    calories: meal.calories,
                                    protein: meal.protein,
                                    fat: meal.fat,
                                    carbs: meal.carbs,
                                    image_url: meal.image_url || ''
                                }}
                            />
                        </div>
                    ))}
                </div>
            </div>

            {/* Résumé nutritionnel et achievement */}
            <div className="mt-6 p-6 bg-gray-50 rounded-lg">
                <h3 className="text-xl font-bold mb-4">📊 Résumé Nutritionnel du Jour</h3>
                <div className="grid grid-cols-2 md:grid-cols-4 gap-6">
                    <div className="text-center">
                        <div className="text-2xl font-bold text-gray-800">{plan.current_macros?.protein_g?.toFixed(1) || 0}g</div>
                        <div className="text-sm text-gray-600">Protéines</div>
                        <div className={`text-xs mt-1 ${plan.achievement?.protein_pct >= 90 ? 'text-green-600' : 'text-orange-600'}`}>
                            {plan.achievement?.protein_pct?.toFixed(0) || 0}% atteint
                        </div>
                    </div>
                    <div className="text-center">
                        <div className="text-2xl font-bold text-gray-800">{plan.current_macros?.fat_g?.toFixed(1) || 0}g</div>
                        <div className="text-sm text-gray-600">Lipides</div>
                        <div className={`text-xs mt-1 ${plan.achievement?.fat_pct >= 90 ? 'text-green-600' : 'text-orange-600'}`}>
                            {plan.achievement?.fat_pct?.toFixed(0) || 0}% atteint
                        </div>
                    </div>
                    <div className="text-center">
                        <div className="text-2xl font-bold text-gray-800">{plan.current_macros?.carbs_g?.toFixed(1) || 0}g</div>
                        <div className="text-sm text-gray-600">Glucides</div>
                        <div className={`text-xs mt-1 ${plan.achievement?.carbs_pct >= 90 ? 'text-green-600' : 'text-orange-600'}`}>
                            {plan.achievement?.carbs_pct?.toFixed(0) || 0}% atteint
                        </div>
                    </div>
                    <div className="text-center">
                        <div className="text-2xl font-bold text-gray-800">
                            {((plan.current_macros?.protein_g * 4 + plan.current_macros?.fat_g * 9 + plan.current_macros?.carbs_g * 4) || 0)?.toFixed(0)} kcal
                        </div>
                        <div className="text-sm text-gray-600">Calories Totales</div>
                    </div>
                </div>
            </div>

            <div className="mt-8 flex gap-4">
                <Link
                    to="/feedback"
                    className="bg-indigo-500 text-white py-2 px-6 rounded-md hover:bg-indigo-600"
                >
                    👍 Donner un Feedback
                </Link>
                <button
                    onClick={fetchPlan}
                    className="bg-green-500 text-white py-2 px-6 rounded-md hover:bg-green-600"
                >
                    🔄 Régénérer le Plan
                </button>
            </div>
        </div>
    );
};

export default Plan;

