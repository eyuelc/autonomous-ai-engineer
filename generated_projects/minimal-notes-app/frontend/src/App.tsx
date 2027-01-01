import React, { useEffect, useState, createContext, ReactNode } from "react";
import { BrowserRouter as Router, Routes, Route, Navigate } from "react-router-dom";
import axios from "axios";
import { HomePage } from "./pages/HomePage";
import { NoteFormPage } from "./pages/NoteFormPage";
import { NavBar } from "./components/NavBar";

export interface Note {
  id: number;
  title: string;
  content: string;
  created_at: string;
}

interface NotesContextProps {
  notes: Note[];
  fetchNotes: () => Promise<void>;
  addNote: (note: Omit<Note, "id" | "created_at">) => Promise<void>;
  deleteNote: (id: number) => Promise<void>;
}

export const NotesContext = createContext<NotesContextProps | undefined>(undefined);

export const NotesProvider: React.FC<{ children: ReactNode }> = ({ children }) => {
  const [notes, setNotes] = useState<Note[]>([]);
  const [loading, setLoading] = useState<boolean>(true);
  const [error, setError] = useState<string | null>(null);

  const baseUrl = import.meta.env.VITE_API_BASE_URL;

  const fetchNotes = async () => {
    setLoading(true);
    try {
      const res = await axios.get<Note[]>(`${baseUrl}/notes`);
      setNotes(res.data);
      setError(null);
    } catch (err: any) {
      setError(err.message || "Error fetching notes");
    } finally {
      setLoading(false);
    }
  };

  const addNote = async (note: Omit<Note, "id" | "created_at">) => {
    try {
      await axios.post(`${baseUrl}/notes`, note);
      await fetchNotes();
    } catch (err: any) {
      setError(err.message || "Error adding note");
    }
  };

  const deleteNote = async (id: number) => {
    try {
      await axios.delete(`${baseUrl}/notes/${id}`);
      await fetchNotes();
    } catch (err: any) {
      setError(err.message || "Error deleting note");
    }
  };

  useEffect(() => {
    fetchNotes();
  }, []);

  return (
    <NotesContext.Provider value={{ notes, fetchNotes, addNote, deleteNote }}>
      {loading && <div className="fixed inset-0 flex items-center justify-center bg-white/50">Loading...</div>}
      {error && <div className="fixed inset-0 flex items-center justify-center bg-red-500 text-white">{error}</div>}
      {!loading && !error && children}
    </NotesContext.Provider>
  );
};

export const App: React.FC = () => {
  return (
    <NotesProvider>
      <Router>
        <NavBar />
        <div className="container mx-auto p-4">
          <Routes>
            <Route path="/" element={<HomePage />} />
            <Route path="/new" element={<NoteFormPage />} />
            <Route path="*" element={<Navigate to="/" replace />} />
          </Routes>
        </div>
      </Router>
    </NotesProvider>
  );
};

export default App;