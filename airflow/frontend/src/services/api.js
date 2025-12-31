import axios from 'axios';

// Utiliser la variable d'environnement pour l'URL de l'API (Vite/React)
// Assurez-vous d'avoir VITE_API_URL dans votre fichier .env du frontend
const API_URL = import.meta.env.VITE_API_URL || 'http://127.0.0.1:8000';

const api = axios.create({
  baseURL: API_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Intercepteur pour ajouter le token JWT à chaque requête
api.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('accessToken');
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

// Exemple d'appel API
export const fetchTDEE = async (profileData) => {
  try {
    const response = await api.post('/tdee/calc', profileData);
    return response.data;
  } catch (error) {
    console.error("Erreur lors de la récupération du TDEE:", error);
    throw error;
  }
};

export default api;