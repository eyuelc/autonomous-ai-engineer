import React, { useEffect, useState } from "react";
import axios from "axios";
import NavBar from '../components/NavBar';
import { NoteList } from "../components/NoteList";

export const HomePage: React.FC = () => {
  const [notes, setNotes] = useState<any[]>([]);
  const [loading, setLoading] = useState<boolean>(true);
  const [error, setError] = useState<string | null>(null);

  const fetchNotes = async () => {
    setLoading(true);
    setError(null);
    try {
      const response = await axios.get(
        `${import.meta.env.VITE_API_BASE_URL}/notes`
      );
      setNotes(response.data);
    } catch (err) {
      setError("Failed to load notes");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchNotes();
  }, []);

  return (
    <div className="min-h-screen bg-gray-50">
      <NavBar />
      <main className="container mx-auto p-4">
        <h1 className="text-2xl font-semibold mb-4">All Notes</h1>
        {loading && <p className="text-gray-600">Loading...</p>}
        {error && <p className="text-red-600">{error}</p>}
        {!loading && !error && (
          <NoteList notes={notes} onDelete={fetchNotes} />
        )}
      </main>
    </div>
  );
};