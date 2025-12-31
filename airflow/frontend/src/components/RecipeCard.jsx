import React from 'react';
import { Link } from 'react-router-dom';

const RecipeCard = ({ recipe }) => {
    return (
        <div className="card w-full bg-white rounded-xl shadow-lg hover:shadow-2xl transition duration-300 overflow-hidden cursor-pointer">
            <img 
                src={recipe.image_url || 'placeholder.jpg'} 
                alt={recipe.title} 
                className="w-full h-48 object-cover"
            />
            <div className="p-4">
                <h3 className="text-xl font-bold text-gray-800 truncate mb-2">{recipe.title}</h3>
                <div className="flex justify-between text-sm text-gray-500">
                    <p>🔥 {recipe.calories.toFixed(0)} Kcal</p>
                    <p>🥩 Protéines: {recipe.protein.toFixed(1)}g</p>
                </div>
                <div className="mt-3 flex justify-between items-center">
                    <span className={`px-2 py-0.5 text-xs font-semibold rounded-full ${recipe.is_vegan ? 'bg-green-100 text-green-800' : 'bg-blue-100 text-blue-800'}`}>
                        {recipe.is_vegan ? 'Vegan' : 'Standard'}
                    </span>
                    <div className="flex space-x-2">
                        <Link
                            to={`/recipe/${recipe.id}`}
                            className="text-indigo-500 hover:text-indigo-700 text-sm"
                        >
                            Voir Détails →
                        </Link>
                        <Link
                            to={`/feedback?recipe_id=${recipe.id}`}
                            className="text-indigo-500 hover:text-indigo-700 text-sm"
                        >
                            Feedback
                        </Link>
                    </div>
                </div>
            </div>
        </div>
    );
};

export default RecipeCard;