import axios from 'axios';

const apiBaseUrl = import.meta.env.VITE_API_BASE_URL ?? '';

const apiClient = axios.create({
  baseURL: apiBaseUrl,
  headers: {
    'Content-Type': 'application/json',
  },
});

export interface Note {
  id: string;
  title: string;
  content: string;
  created_at: string;
}

export const getNotes = async (): Promise<Note[]> => {
  const response = await apiClient.get<Note[]>('/notes');
  return response.data;
};

export const createNote = async (note: Omit<Note, 'id' | 'created_at'>): Promise<Note> => {
  const response = await apiClient.post<Note>('/notes', note);
  return response.data;
};

export const deleteNote = async (id: string): Promise<void> => {
  await apiClient.delete<void>(`/notes/${id}`);
};