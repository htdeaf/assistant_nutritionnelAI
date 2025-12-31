import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import api, { fetchTDEE } from '../services/api';

const Profile = () => {
  const navigate = useNavigate();

  const [profileData, setProfileData] = useState({
    age: '',
    gender: 'male',
    weight: '',
    height: '',
    activity_level: 'sedentary',
    sleep_hours: '',
    water_intake: '',
    stress_level: '',
    meals_per_day: '',
    sugar_intake: '',
    fast_food_frequency: '',
    sport_per_week: '',
    goal: 'maintenance',
    allergies: '',
    dietary_restrictions: '',
    // Medical fields
    blood_sugar: '',
    cholesterol_ldl: '',
    vitamin_d: ''
  });

  const [loading, setLoading] = useState(false);

  const handleChange = (e) => {
    const { name, value } = e.target;
    setProfileData((prev) => ({ ...prev, [name]: value }));
  };

  const _toInt = (v) => {
    const n = parseInt(v, 10);
    return Number.isNaN(n) ? null : n;
  };

  const _toFloatOrNull = (v) => {
    if (v === '' || v === null || v === undefined) return null;
    const f = parseFloat(v);
    return Number.isNaN(f) ? null : f;
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    // Basic client-side validation
    if (!profileData.age || !profileData.weight || !profileData.height) {
      alert('Merci de renseigner l’âge, le poids et la taille.');
      return;
    }

    setLoading(true);

    try {
      const dataToSend = {
        ...profileData,
        age: _toInt(profileData.age),
        weight: _toFloatOrNull(profileData.weight),
        height: _toFloatOrNull(profileData.height),
        blood_sugar: _toFloatOrNull(profileData.blood_sugar),
        cholesterol_ldl: _toFloatOrNull(profileData.cholesterol_ldl),
        vitamin_d: _toFloatOrNull(profileData.vitamin_d)
      };

      // Update profile on backend
      await api.put('/profiles/me', dataToSend);

      // Use fetchTDEE which returns response.data (so we get the raw object)
      const tdeePayload = {
        age: dataToSend.age,
        gender: dataToSend.gender,
        weight: dataToSend.weight,
        height: dataToSend.height,
        activity_level: dataToSend.activity_level,
        sleep_hours: _toFloatOrNull(profileData.sleep_hours),
        water_intake: _toFloatOrNull(profileData.water_intake),
        stress_level: _toInt(profileData.stress_level),
        meals_per_day: _toInt(profileData.meals_per_day),
        sugar_intake: _toFloatOrNull(profileData.sugar_intake),
        fast_food_frequency: _toInt(profileData.fast_food_frequency),
        sport_per_week: _toInt(profileData.sport_per_week),
        goal: dataToSend.goal
      };

      const tdeeData = await fetchTDEE(tdeePayload);
      // fetchTDEE is expected to return response.data, so tdeeData.tdee exists
      const tdeeValue = tdeeData?.tdee ?? null;

      if (tdeeValue == null) {
        alert('Profil mis à jour, mais impossible de calculer le TDEE (réponse invalide du serveur).');
        navigate('/tdee');
        return;
      }

      alert(`Profil mis à jour ! TDEE estimé : ${Number(tdeeValue).toFixed(0)} kcal/j`);
      navigate('/tdee', { state: tdeeData });
    } catch (err) {
      // Extract useful message (works for axios and generic errors)
      const msg =
        err?.response?.data?.detail ||
        err?.response?.data?.message ||
        err?.message ||
        'Erreur lors de la mise à jour du profil.';
      console.error('Profile submit error:', err);
      alert(msg);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="max-w-md mx-auto mt-10 p-6 bg-white rounded-lg shadow-md">
      <h2 className="text-2xl font-bold mb-6">Mon Profil</h2>

      <form onSubmit={handleSubmit}>
        {/* Age */}
        <label className="block mb-4">
          <span className="text-gray-700">Âge</span>
          <input
            type="number"
            name="age"
            min="0"
            value={profileData.age}
            onChange={handleChange}
            required
            className="mt-1 block w-full border rounded-md"
          />
        </label>

        {/* Weight */}
        <label className="block mb-4">
          <span className="text-gray-700">Poids (kg)</span>
          <input
            type="number"
            name="weight"
            step="0.1"
            min="0"
            value={profileData.weight}
            onChange={handleChange}
            required
            className="mt-1 block w-full border rounded-md"
          />
        </label>

        {/* Height */}
        <label className="block mb-4">
          <span className="text-gray-700">Taille (cm)</span>
          <input
            type="number"
            name="height"
            step="0.1"
            min="0"
            value={profileData.height}
            onChange={handleChange}
            required
            className="mt-1 block w-full border rounded-md"
          />
        </label>

        {/* Gender */}
        <label className="block mb-4">
          <span className="text-gray-700">Genre</span>
          <select
            name="gender"
            value={profileData.gender}
            onChange={handleChange}
            className="mt-1 block w-full border rounded-md"
          >
            <option value="male">Homme</option>
            <option value="female">Femme</option>
          </select>
        </label>

        {/* Activity */}
        <label className="block mb-4">
          <span className="text-gray-700">Niveau d'activité</span>
          <select
            name="activity_level"
            value={profileData.activity_level}
            onChange={handleChange}
            className="mt-1 block w-full border rounded-md"
          >
            <option value="sedentary">Sédentaire</option>
            <option value="lightly_active">Légèrement actif</option>
            <option value="moderate">Modéré</option>
            <option value="very_active">Très actif</option>
            <option value="athlete">Athlète</option>
          </select>
        </label>

        {/* Sleep Hours */}
        <label className="block mb-4">
          <span className="text-gray-700">Heures de sommeil par nuit</span>
          <input
            type="number"
            name="sleep_hours"
            step="0.5"
            min="0"
            max="24"
            value={profileData.sleep_hours}
            onChange={handleChange}
            className="mt-1 block w-full border rounded-md"
          />
        </label>

        {/* Water Intake */}
        <label className="block mb-4">
          <span className="text-gray-700">Apport en eau quotidien (L)</span>
          <input
            type="number"
            name="water_intake"
            step="0.1"
            min="0"
            value={profileData.water_intake}
            onChange={handleChange}
            className="mt-1 block w-full border rounded-md"
          />
        </label>

        {/* Stress Level */}
        <label className="block mb-4">
          <span className="text-gray-700">Niveau de stress (1-10)</span>
          <input
            type="number"
            name="stress_level"
            min="1"
            max="10"
            value={profileData.stress_level}
            onChange={handleChange}
            className="mt-1 block w-full border rounded-md"
          />
        </label>

        {/* Meals per Day */}
        <label className="block mb-4">
          <span className="text-gray-700">Nombre de repas par jour</span>
          <input
            type="number"
            name="meals_per_day"
            min="1"
            max="10"
            value={profileData.meals_per_day}
            onChange={handleChange}
            className="mt-1 block w-full border rounded-md"
          />
        </label>

        {/* Sugar Intake */}
        <label className="block mb-4">
          <span className="text-gray-700">Apport en sucre quotidien (g)</span>
          <input
            type="number"
            name="sugar_intake"
            step="1"
            min="0"
            value={profileData.sugar_intake}
            onChange={handleChange}
            className="mt-1 block w-full border rounded-md"
          />
        </label>

        {/* Fast Food Frequency */}
        <label className="block mb-4">
          <span className="text-gray-700">Fréquence fast-food par semaine</span>
          <input
            type="number"
            name="fast_food_frequency"
            min="0"
            value={profileData.fast_food_frequency}
            onChange={handleChange}
            className="mt-1 block w-full border rounded-md"
          />
        </label>

        {/* Sport per Week */}
        <label className="block mb-4">
          <span className="text-gray-700">Séances de sport par semaine</span>
          <input
            type="number"
            name="sport_per_week"
            min="0"
            value={profileData.sport_per_week}
            onChange={handleChange}
            className="mt-1 block w-full border rounded-md"
          />
        </label>

        {/* Goal */}
        <label className="block mb-4">
          <span className="text-gray-700">Objectif</span>
          <select
            name="goal"
            value={profileData.goal}
            onChange={handleChange}
            className="mt-1 block w-full border rounded-md"
          >
            <option value="maintenance">Maintien</option>
            <option value="loss">Perte de poids</option>
            <option value="gain">Prise de masse</option>
          </select>
        </label>

        {/* Allergies */}
        <label className="block mb-4">
          <span className="text-gray-700">Allergies</span>
          <input
            type="text"
            name="allergies"
            value={profileData.allergies}
            onChange={handleChange}
            className="mt-1 block w-full border rounded-md"
            placeholder="Ex: gluten, noix..."
          />
        </label>

        {/* Dietary restrictions */}
        <label className="block mb-4">
          <span className="text-gray-700">Contraintes alimentaires</span>
          <input
            type="text"
            name="dietary_restrictions"
            value={profileData.dietary_restrictions}
            onChange={handleChange}
            className="mt-1 block w-full border rounded-md"
            placeholder="Ex: vegan, halal, low-carb..."
          />
        </label>

        {/* Medical fields */}
        <label className="block mb-4">
          <span className="text-gray-700">Glycémie (mmol/L)</span>
          <input
            type="number"
            step="0.1"
            name="blood_sugar"
            value={profileData.blood_sugar}
            onChange={handleChange}
            className="mt-1 block w-full border rounded-md"
          />
        </label>

        <label className="block mb-4">
          <span className="text-gray-700">Cholestérol LDL (g/L)</span>
          <input
            type="number"
            step="0.1"
            name="cholesterol_ldl"
            value={profileData.cholesterol_ldl}
            onChange={handleChange}
            className="mt-1 block w-full border rounded-md"
          />
        </label>

        <label className="block mb-6">
          <span className="text-gray-700">Vitamine D (ng/mL)</span>
          <input
            type="number"
            step="0.1"
            name="vitamin_d"
            value={profileData.vitamin_d}
            onChange={handleChange}
            className="mt-1 block w-full border rounded-md"
          />
        </label>

        <button
          type="submit"
          disabled={loading}
          className={`w-full py-2 rounded transition ${loading ? 'bg-gray-400 text-white' : 'bg-blue-600 text-white hover:bg-blue-700'}`}
        >
          {loading ? 'Traitement...' : 'Enregistrer et Calculer TDEE'}
        </button>
      </form>
    </div>
  );
};

export default Profile;