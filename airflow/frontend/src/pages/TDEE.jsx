import React from 'react';
import { useLocation, Link } from 'react-router-dom';
// import { Doughnut } from 'react-chartjs-2'; // Nécessite l'installation de react-chartjs-2

const TDEE = () => {
  const location = useLocation();
  const stateData = location.state || {};
  const tdee = stateData.tdee || 2500;
  const lifestyle_score = stateData.lifestyle_score || 5.0;
  const recommendations = stateData.recommendations || [];

  // Exemple simple de répartition des calories
  const goal_deficit = 200; // Simuler un déficit pour la perte de poids
  const target_calories = tdee - goal_deficit;

  const chartData = {
    labels: ['Dépense Énergétique Totale', 'Déficit (Objectif Perte)'],
    datasets: [
      {
        data: [target_calories, goal_deficit],
        backgroundColor: ['#4F46E5', '#EF4444'],
        hoverBackgroundColor: ['#6366F1', '#F87171'],
      },
    ],
  };

  return (
    <div className="max-w-3xl mx-auto p-6 bg-white rounded-xl shadow-2xl mt-10 text-center">
      <h2 className="text-4xl font-extrabold text-indigo-700 mb-4">
        📊 Votre Résultat TDEE
      </h2>
      <p className="text-gray-600 mb-8">
        Basé sur votre profil, voici votre dépense énergétique journalière et votre objectif calorique net.
      </p>

      <div className="flex justify-center items-center mb-8">
        {/* <div style={{ width: '250px', height: '250px' }}>
          <Doughnut data={chartData} />
        </div> */}
        <div className="ml-10 text-left">
          <p className="text-lg text-gray-700">Votre Dépense Totale (TDEE):</p>
          <p className="text-5xl font-black text-indigo-500">{tdee} Kcal</p>
          <p className="mt-4 text-lg text-gray-700">Score de Style de Vie:</p>
          <p className="text-4xl font-black text-blue-500">{lifestyle_score}/10</p>
          <p className="mt-4 text-lg text-gray-700">Objectif Calorique Net:</p>
          <p className="text-4xl font-black text-green-500">{target_calories} Kcal</p>
        </div>
      </div>

      {recommendations.length > 0 && (
        <div className="mb-8">
          <h3 className="text-2xl font-bold text-indigo-700 mb-4">Recommandations Personnalisées</h3>
          <ul className="list-disc list-inside text-gray-700 space-y-2">
            {recommendations.map((rec, index) => (
              <li key={index} className="text-lg">{rec}</li>
            ))}
          </ul>
        </div>
      )}

      <p className="text-gray-700 mb-6">
        Maintenant que nous connaissons vos besoins, passons à la génération de votre plan alimentaire personnalisé.
      </p>
      
      <Link to="/recommendation" className="bg-green-600 hover:bg-green-700 text-white font-bold py-3 px-8 rounded-lg transition duration-300 transform hover:scale-105">
        Générer mon Plan Alimentaire
      </Link>
    </div>
  );
};

export default TDEE;