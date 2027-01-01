import { createContext, useState, useEffect, ReactNode, FC, Dispatch, SetStateAction } from 'react';
import axios from 'axios';

export interface Note {
  id: number;
  title: string;
  content: string;
  created_at: string;
}

interface NotesContextProps {
  notes: Note[];
  loading: boolean;
  error: string | null;
  refreshNotes: () => void;
  addNote: (title: string, content: string) => Promise<void>;
  deleteNote: (id: number) => Promise<void>;
}

export const NotesContext = createContext<NotesContextProps>({
  notes: [],
  loading: false,
  error: null,
  refreshNotes: () => {},
  addNote: async () => {},
  deleteNote: async () => {}
});

export const NotesProvider: FC<{ children: ReactNode }> = ({ children }) => {
  const [notes, setNotes] = useState<Note[]>([]);
  const [loading, setLoading] = useState<boolean>(false);
  const [error, setError] = useState<string | null>(null);

  const api = axios.create({
    baseURL: import.meta.env.VITE_API_BASE_URL
  });

  const fetchNotes = async () => {
    setLoading(true);
    setError(null);
    try {
      const response = await api.get<Note[]>('/notes');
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

  const addNote = async (title: string, content: string) => {
    setLoading(true);
    setError(null);
    try {
      await api.post('/notes', { title, content });
      await fetchNotes();
    } catch (err) {
      setError('Failed to add note');
    } finally {
      setLoading(false);
    }
  };

  const deleteNote = async (id: number) => {
    setLoading(true);
    setError(null);
    try {
      await api.delete(`/notes/${id}`);
      await fetchNotes();
    } catch (err) {
      setError('Failed to delete note');
    } finally {
      setLoading(false);
    }
  };

  const refreshNotes = () => {
    fetchNotes();
  };

  return (
    <NotesContext.Provider
      value={{
        notes,
        loading,
        error,
        refreshNotes,
        addNote,
        deleteNote
      }}
    >
      {children}
    </NotesContext.Provider>
  );
};