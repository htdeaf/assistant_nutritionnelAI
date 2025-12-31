import React, { useState } from 'react';
import api from '../services/api'; 
import { useNavigate } from 'react-router-dom';

const MedicalData = () => {
  const [medicalData, setMedicalData] = useState({
    blood_sugar: '',
    cholesterol_ldl: '',
    cholesterol_hdl: '',
    vitamin_d: '',
    blood_pressure_systolic: '',
    blood_pressure_diastolic: '',
    triglycerides: ''
  });
  const [loading, setLoading] = useState(false);
  const [message, setMessage] = useState('');
  const navigate = useNavigate();

  const handleChange = (e) => {
    setMedicalData({ ...medicalData, [e.target.name]: e.target.value });
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    setMessage('');

    // Conversion des chaînes vides en null pour l'API
    const dataToSend = Object.fromEntries(
        Object.entries(medicalData).map(([key, value]) => [key, value === '' ? null : parseFloat(value)])
    );

    try {
      // Endpoint pour enregistrer les analyses médicales
      await api.post('/medical/records', dataToSend); 
      
      setMessage('Données médicales enregistrées. Ces informations affineront vos recommandations!');
      setTimeout(() => navigate('/tdee'), 2000);
      
    } catch (error) {
      setMessage(`Erreur lors de l'enregistrement: ${error.response?.data?.detail || 'Problème de connexion.'}`);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="max-w-lg mx-auto p-8 bg-gradient-to-br from-white to-red-50 rounded-xl shadow-2xl mt-10">
      <h2 className="text-3xl font-bold text-red-700 mb-6 flex items-center">
        🧪 Analyses Médicales
      </h2>
      <p className="mb-6 text-gray-600">
        Vos résultats d'analyses (optionnels) aident l'IA à identifier des contraintes de santé 
        (diabète, cholestérol, tension) pour vous proposer le régime le plus sûr et adapté.
      </p>
      
      <form onSubmit={handleSubmit} className="space-y-5">
        
        <label className="block">
          <span className="text-gray-700 font-medium">Glycémie (mg/dL)</span>
          <input 
            type="number" 
            name="blood_sugar" 
            value={medicalData.blood_sugar} 
            onChange={handleChange} 
            step="0.1" 
            placeholder="Ex: 95" 
            className="mt-1 block w-full rounded-md border-red-300 shadow-sm focus:border-red-500 focus:ring focus:ring-red-200 focus:ring-opacity-50"
          />
          <p className="text-xs text-gray-500 mt-1">À jeun, pour le modèle de régime diabétique.</p>
        </label>
        
        <div className="grid grid-cols-2 gap-4">
          <label className="block">
            <span className="text-gray-700 font-medium">Cholestérol LDL (mg/dL)</span>
            <input 
              type="number" 
              name="cholesterol_ldl" 
              value={medicalData.cholesterol_ldl} 
              onChange={handleChange} 
              step="0.1" 
              placeholder="Ex: 120" 
              className="mt-1 block w-full rounded-md border-red-300 shadow-sm focus:border-red-500 focus:ring focus:ring-red-200"
            />
          </label>
          
          <label className="block">
            <span className="text-gray-700 font-medium">Cholestérol HDL (mg/dL)</span>
            <input 
              type="number" 
              name="cholesterol_hdl" 
              value={medicalData.cholesterol_hdl} 
              onChange={handleChange} 
              step="0.1" 
              placeholder="Ex: 60" 
              className="mt-1 block w-full rounded-md border-red-300 shadow-sm focus:border-red-500 focus:ring focus:ring-red-200"
            />
          </label>
        </div>
        
        <label className="block">
          <span className="text-gray-700 font-medium">Vitamine D (ng/mL)</span>
          <input 
            type="number" 
            name="vitamin_d" 
            value={medicalData.vitamin_d} 
            onChange={handleChange} 
            step="1" 
            placeholder="Ex: 35" 
            className="mt-1 block w-full rounded-md border-red-300 shadow-sm focus:border-red-500 focus:ring focus:ring-red-200"
          />
          <p className="text-xs text-gray-500 mt-1">Si carence, l'IA ajoutera des aliments enrichis.</p>
        </label>

        <div className="grid grid-cols-2 gap-4">
          <label className="block">
            <span className="text-gray-700 font-medium">Tension Systolique (mmHg)</span>
            <input 
              type="number" 
              name="blood_pressure_systolic" 
              value={medicalData.blood_pressure_systolic} 
              onChange={handleChange} 
              step="1" 
              placeholder="Ex: 120" 
              className="mt-1 block w-full rounded-md border-red-300 shadow-sm focus:border-red-500 focus:ring focus:ring-red-200"
            />
          </label>
          
          <label className="block">
            <span className="text-gray-700 font-medium">Tension Diastolique (mmHg)</span>
            <input 
              type="number" 
              name="blood_pressure_diastolic" 
              value={medicalData.blood_pressure_diastolic} 
              onChange={handleChange} 
              step="1" 
              placeholder="Ex: 80" 
              className="mt-1 block w-full rounded-md border-red-300 shadow-sm focus:border-red-500 focus:ring focus:ring-red-200"
            />
          </label>
        </div>

        <label className="block">
          <span className="text-gray-700 font-medium">Triglycérides (mg/dL)</span>
          <input 
            type="number" 
            name="triglycerides" 
            value={medicalData.triglycerides} 
            onChange={handleChange} 
            step="0.1" 
            placeholder="Ex: 150" 
            className="mt-1 block w-full rounded-md border-red-300 shadow-sm focus:border-red-500 focus:ring focus:ring-red-200"
          />
        </label>

        <button 
          type="submit" 
          disabled={loading} 
          className="w-full bg-red-600 text-white py-3 px-4 rounded-md hover:bg-red-700 transition duration-150 disabled:bg-red-300 font-semibold"
        >
          {loading ? 'Enregistrement...' : 'Enregistrer les Analyses et Continuer'}
        </button>
      </form>
      {message && <p className="mt-5 text-center text-sm text-green-600">{message}</p>}
    </div>
  );
};

export default MedicalData;
