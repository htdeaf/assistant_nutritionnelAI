import React from 'react';
import { BrowserRouter as Router, Routes, Route } from 'react-router-dom';
import Navbar from './components/Navbar';
import ProtectedRoute from './components/ProtectedRoute';
import Home from './pages/Home';
import Login from './pages/Login';
import Register from './pages/Register';
import Profile from './pages/Profile';
import MedicalData from './pages/MedicalData';
import TDEE from './pages/TDEE';
import DietSelection from './pages/DietSelection';
import Recommendation from './pages/Recommendation';
import Plan from './pages/Plan';
import RecipeDetail from './pages/RecipeDetail';
import Feedback from './pages/Feedback';
import History from './pages/History';
import './styles/tailwind.css';

function App() {
  return (
    <Router>
      <div className="min-h-screen bg-gray-50">
        <Navbar />
        <Routes>
          <Route path="/" element={<Home />} />
          <Route path="/login" element={<Login />} />
          <Route path="/register" element={<Register />} />
          <Route path="/profile" element={<ProtectedRoute><Profile /></ProtectedRoute>} />
          <Route path="/medical" element={<ProtectedRoute><MedicalData /></ProtectedRoute>} />
          <Route path="/tdee" element={<ProtectedRoute><TDEE /></ProtectedRoute>} />
          <Route path="/diet-selection" element={<ProtectedRoute><DietSelection /></ProtectedRoute>} />
          <Route path="/recommendation" element={<ProtectedRoute><Recommendation /></ProtectedRoute>} />
          <Route path="/plan" element={<ProtectedRoute><Plan /></ProtectedRoute>} />
          <Route path="/recipe/:recipeId" element={<ProtectedRoute><RecipeDetail /></ProtectedRoute>} />
          <Route path="/feedback" element={<ProtectedRoute><Feedback /></ProtectedRoute>} />
          <Route path="/history" element={<ProtectedRoute><History /></ProtectedRoute>} />
        </Routes>
      </div>
    </Router>
  );
}

export default App;

