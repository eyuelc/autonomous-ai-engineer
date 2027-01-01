import React from 'react';
import { NavLink } from 'react-router-dom';

const Header: React.FC = () => {
  return (
    <header className="bg-blue-600 text-white p-4">
      <nav className="container mx-auto flex justify-between items-center">
        <h1 className="text-xl font-bold">Task Manager</h1>
        <div className="space-x-4">
          <NavLink to="/tasks" className="hover:underline">
            Tasks
          </NavLink>
          <NavLink to="/login" className="hover:underline">
            Login
          </NavLink>
        </div>
      </nav>
    </header>
  );
};

export default Header;