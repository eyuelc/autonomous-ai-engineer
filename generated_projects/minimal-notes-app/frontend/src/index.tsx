import React from 'react';
import { createRoot } from 'react-dom/client';
import {
  BrowserRouter as Router,
  Routes,
  Route,
  Navigate,
} from 'react-router-dom';
import { NotesProvider } from "./context/NotesContext";
import NavBar from './components/NavBar';
import HomePage from './pages/HomePage';
import NoteFormPage from './pages/NoteFormPage';
import './index.css';

const App: React.FC = () => (
  <Router>
    <NotesProvider>
      <NavBar />
      <div className="min-h-screen bg-gray-100 py-4">
        <Routes>
          <Route path="/" element={<HomePage />} />
          <Route path="/new" element={<NoteFormPage />} />
          <Route path="*" element={<Navigate to="/" replace />} />
        </Routes>
      </div>
    </NotesProvider>
  </Router>
);

const container = document.getElementById('root');
if (!container) throw new Error('Root element not found');
createRoot(container).render(
  <React.StrictMode>
    <App />
  </React.StrictMode>
);