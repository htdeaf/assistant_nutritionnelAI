import api from './api';

/**
 * Service d'authentification pour le frontend
 */

// Enregistrer le token dans localStorage
export const setToken = (token) => {
  localStorage.setItem('accessToken', token);
};

// Récupérer le token depuis localStorage
export const getToken = () => {
  return localStorage.getItem('accessToken');
};

// Supprimer le token
export const removeToken = () => {
  localStorage.removeItem('accessToken');
};

// Vérifier si l'utilisateur est connecté
export const isAuthenticated = () => {
  return !!getToken();
};

// Connexion
export const login = async (email, password) => {
  try {
    const response = await api.post('/auth/login', {
      email,
      password
    });
    
    if (response.data.access_token) {
      setToken(response.data.access_token);
    }
    
    return response.data;
  } catch (error) {
    console.error('Erreur de connexion:', error);
    throw error;
  }
};

// Inscription
export const register = async (email, password) => {
  try {
    const response = await api.post('/auth/register', {
      email,
      password
    });
    return response.data;
  } catch (error) {
    console.error('Erreur d\'inscription:', error);
    throw error;
  }
};

// Déconnexion
export const logout = () => {
  removeToken();
};
