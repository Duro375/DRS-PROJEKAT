
import { useState, useEffect } from 'react'
import { LoginForm } from '../components/auth/LoginForm';
import { Routes, Route, Navigate } from "react-router-dom";
import TestPage from "./pages/TestPage"
import RegisterPage from "./pages/TestRegistrationPage"
import AdminPage from "./pages/TestAdmin"

export default function App() {
  return (
    <Routes>
      <Route path="/"     element={<TestPage />} />
      <Route path="/test" element={<TestPage />} />
      <Route path="/reg" element={<RegisterPage />} />
      <Route path="/admin" element={<AdminPage />} />

    </Routes>
  );
}

