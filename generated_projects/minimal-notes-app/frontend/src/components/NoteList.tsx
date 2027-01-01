import React, { useEffect, useState } from 'react';
import axios from 'axios';
import NoteItem from './NoteItem';

interface Note {
  id: number;
  title: string;
  content: string;
}

const NoteList: React.FC = () => {
  const [notes, setNotes] = useState<Note[]>([]);
  const [loading, setLoading] = useState<boolean>(true);
  const [error, setError] = useState<string | null>(null);

  const fetchNotes = async () => {
    setLoading(true);
    setError(null);
    try {
      const response = await axios.get<Note[]>(`${import.meta.env.VITE_API_BASE_URL}/notes`);
      setNotes(response.data);
    } catch (err) {
      setError('Failed to load notes');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchNotes();
  }, []);

  if (loading) {
    return <div className="flex justify-center items-center py-8">Loading notes...</div>;
  }

  if (error) {
    return <div className="text-red-600 text-center py-8">{error}</div>;
  }

  return (
    <div className="space-y-4">
      {notes.length === 0 ? (
        <p className="text-center text-gray-500">No notes available.</p>
      ) : (
        notes.map((note) => (
          <NoteItem key={note.id} note={note} onDelete={fetchNotes} />
        ))
      )}
    </div>
  );
};

export default NoteList;