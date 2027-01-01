
import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import axios from 'axios';
import { NoteForm } from '../components/NoteForm';
import { NavBar } from '../components/NavBar';

const NoteFormPage: React.FC = () => {
  const navigate = useNavigate();
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const handleSubmit = async (title: string, content: string) => {
    setLoading(true);
    setError(null);

    try {
      await axios.post(
        `${import.meta.env.VITE_API_BASE_URL}/notes/`,
        { title, content }
      );

      navigate('/');
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Failed to create note');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-gray-50">
      <NavBar />

      <div className="max-w-2xl mx-auto p-4">
        <h1 className="text-2xl font-bold mb-4">Add New Note</h1>

        {error && (
          <div className="bg-red-100 text-red-700 p-2 rounded mb-4">
            {error}
          </div>
        )}

        {loading ? (
          <p>Saving your note...</p>
        ) : (
          <NoteForm onSubmit={handleSubmit} />
        )}
      </div>
    </div>
  );
};

export default NoteFormPage;
