import { Link, NavLink } from 'react-router-dom';
import { Home, Pencil } from 'lucide-react';

const NavBar: React.FC = () => {
  return (
    <nav className="bg-white shadow-md">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex justify-between h-16">
          <div className="flex items-center">
            <Link to="/" className="flex items-center space-x-2">
              <Home className="h-6 w-6 text-indigo-600" />
              <span className="font-semibold text-indigo-600 text-xl">NotesApp</span>
            </Link>
          </div>
          <div className="flex items-center space-x-4">
            <NavLink
              to="/"
              className={({ isActive }) =>
                isActive
                  ? 'text-indigo-600 font-medium'
                  : 'text-gray-600 hover:text-indigo-600'
              }
            >
              Home
            </NavLink>
            <NavLink
              to="/add"
              className={({ isActive }) =>
                isActive
                  ? 'text-indigo-600 font-medium'
                  : 'text-gray-600 hover:text-indigo-600'
              }
            >
              <Pencil className="h-5 w-5 inline-block mr-1" />
              New Note
            </NavLink>
          </div>
        </div>
      </div>
    </nav>
  );
};

export default NavBar;