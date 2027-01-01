import React, { useState } from 'react';
import axios from 'axios';
import { Trash2 } from 'lucide-react';
import { Note } from '../types';

interface NoteItemProps {
  note: Note;
  onDelete: (id: string) => void;
}

const NoteItem: React.FC<NoteItemProps> = ({ note, onDelete }) => {
  const [isDeleting, setIsDeleting] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const handleDelete = async () => {
    setIsDeleting(true);
    setError(null);
    try {
      await axios.delete(`${import.meta.env.VITE_API_BASE_URL}/notes/${note.id}`);
      onDelete(note.id);
    } catch (err) {
      setError('Failed to delete note');
      console.error(err);
    } finally {
      setIsDeleting(false);
    }
  };

  return (
    <div className="bg-white rounded-lg shadow p-4 mb-4 flex justify-between items-start">
      <div className="flex-1">
        <h3 className="font-semibold text-lg mb-2">{note.title}</h3>
        <p className="text-gray-700">{note.content}</p>
      </div>
      <div className="flex flex-col items-end">
        {error && <p className="text-red-600 text-sm mb-2">{error}</p>}
        <button
          onClick={handleDelete}
          disabled={isDeleting}
          className="text-red-600 hover:text-red-800 focus:outline-none"
          aria-label="Delete note"
        >
          {isDeleting ? (
            <svg
              className="animate-spin h-5 w-5 text-red-600"
              viewBox="0 0 24 24"
            >
              <circle
                className="opacity-25"
                cx="12"
                cy="12"
                r="10"
                stroke="currentColor"
                strokeWidth="4"
              ></circle>
              <path
                className="opacity-75"
                fill="currentColor"
                d="M4 12a8 8 0 018-8v4a4 4 0 00-4 4H4z"
              ></path>
            </svg>
          ) : (
            <Trash2 size={20} />
          )}
        </button>
      </div>
    </div>
  );
};

export default NoteItem;