import React from 'react'
import { Link, useLocation } from 'react-router-dom'
import { Upload, Home, Ghost, Activity } from 'lucide-react'
import SystemStatus from './SystemStatus'

const Header: React.FC = () => {
  const location = useLocation()

  return (
    <header className="bg-spooky-dark-gray/80 backdrop-blur-md border-b border-halloween-gray/20 sticky top-0 z-50">
      <div className="container mx-auto px-4 py-4">
        <div className="flex items-center justify-between">
          {/* Logo */}
          <Link to="/" className="flex items-center space-x-3 group">
            <div className="relative">
              <Ghost className="h-8 w-8 text-halloween-orange group-hover:animate-float transition-all duration-300" />
              <div className="absolute -top-1 -right-1 w-3 h-3 bg-halloween-green rounded-full animate-pulse"></div>
            </div>
            <div>
              <h1 className="spooky-text text-2xl font-bold">Halloween Streams</h1>
              <p className="text-halloween-gray text-sm">👻 Spooky Video Platform 🎃</p>
            </div>
          </Link>

          {/* Navigation */}
          <nav className="flex items-center space-x-6">
            <Link
              to="/"
              className={`flex items-center space-x-2 px-4 py-2 rounded-lg transition-all duration-200 ${
                location.pathname === '/'
                  ? 'bg-halloween-orange text-white shadow-lg'
                  : 'text-halloween-gray hover:text-halloween-orange hover:bg-halloween-orange/10'
              }`}
            >
              <Home className="h-5 w-5" />
              <span className="font-medium">Home</span>
            </Link>

            <Link
              to="/upload"
              className={`flex items-center space-x-2 px-4 py-2 rounded-lg transition-all duration-200 ${
                location.pathname === '/upload'
                  ? 'bg-halloween-purple text-white shadow-lg'
                  : 'text-halloween-gray hover:text-halloween-purple hover:bg-halloween-purple/10'
              }`}
            >
              <Upload className="h-5 w-5" />
              <span className="font-medium">Upload</span>
            </Link>

            {/* System Status Dropdown */}
            <div className="relative group">
              <button className="flex items-center space-x-2 px-4 py-2 rounded-lg transition-all duration-200 text-halloween-gray hover:text-halloween-orange hover:bg-halloween-orange/10">
                <Activity className="h-5 w-5" />
                <span className="font-medium">System</span>
              </button>
              
              {/* Dropdown Content */}
              <div className="absolute right-0 top-full mt-2 w-96 opacity-0 invisible group-hover:opacity-100 group-hover:visible transition-all duration-200 z-50">
                <div className="bg-spooky-dark-gray/95 backdrop-blur-md border border-halloween-gray/20 rounded-lg shadow-2xl p-4">
                  <SystemStatus />
                </div>
              </div>
            </div>
          </nav>
        </div>
      </div>
    </header>
  )
}

export default Header
