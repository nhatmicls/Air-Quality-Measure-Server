/**
 * Main Application Component
 */

import React, { useEffect } from 'react';
import { BrowserRouter, Routes, Route } from 'react-router-dom';
import { Dashboard } from './components/dashboard';
import { DeviceRegistrationDashboard } from './components/admin';
import { Navigation } from './components/Navigation';
import { useAppStore } from './stores/useAppStore';
import './App.css';

function App() {
  const darkMode = useAppStore((state) => state.darkMode);

  // Apply theme to document
  useEffect(() => {
    document.documentElement.setAttribute('data-theme', darkMode ? 'dark' : 'light');
  }, [darkMode]);

  return (
    <BrowserRouter>
      <div className="app">
        <Navigation />
        <Routes>
          <Route path="/" element={<Dashboard />} />
          <Route path="/admin" element={<DeviceRegistrationDashboard />} />
        </Routes>
      </div>
    </BrowserRouter>
  );
}

export default App;
