import { useState, useEffect } from 'react'
import { LoginForm } from '../components/auth/LoginForm';
import { RegisterForm } from '../components/auth/RegisterForm';
import { Routes, Route, Navigate } from "react-router-dom";
import AdminPage from "./pages/Admin"
import RequestList from "./pages/AdminRequests"
import ProtectedRoute from "../components/protected_route/ProtectedRoute";
import LandingPage from "./pages/LandingPage"
import TrailsPage from "./pages/TrailsPage";
import TrailFormPage from "./pages/TrailFormPage";
import Layout from "../components/layout/Layout";
import UpdateFormPage from './pages/UpdateFormPage';
import FavoriteTrailsPage from "./pages/FavoriteTrailsPage";
import TrailDetailsPage from "./pages/TrailDetailsPage";
import UserInfo from "./pages/UserInfo";

// Tu se registruju sve rute koje su dostupne u aplikaciji. Za svaku rutu se navodi putanja i komponenta koja se prikazuje kada korisnik poseti tu putanju.
// Rute se registruju u <ProtectedRoute> komponenti koja proverava da li korisnik ima pristup toj ruti. Ako korisnik nema pristup, prikazuje se poruka o nedostatku dozvole i dugme za odjavu.
// Polje requiredRole se popunjava u zavisnosti od toga za sta je komponenta odnosno : all_roles za guests, admin za admina
// author za autore i reader za obicne korisnike

export default function App() {
  return (
    <Routes>
      <Route path="/login" element={<LoginForm />} />
      <Route path="/register" element={<RegisterForm />} />
      <Route element={<Layout />}>
        <Route path="/admin" element={<ProtectedRoute requiredRole="admin"><AdminPage /></ProtectedRoute>} />
        <Route path="/admin/requests" element={<ProtectedRoute requiredRole="admin"><RequestList /></ProtectedRoute>} />
        <Route path="/trails" element={<ProtectedRoute requiredRole="all_roles"><TrailsPage /></ProtectedRoute>} />
        <Route path="/trails/:id" element={<ProtectedRoute requiredRole="all_roles"><TrailDetailsPage /></ProtectedRoute>} />
        <Route path="/trails/new" element={<ProtectedRoute requiredRole="author"><TrailFormPage /></ProtectedRoute>} />
        <Route path="/trails/:id/edit" element={<ProtectedRoute requiredRole="author"><UpdateFormPage /></ProtectedRoute>} />
        <Route path="/fav_trails" element={<ProtectedRoute requiredRole="all_roles"><FavoriteTrailsPage /></ProtectedRoute>} />
        <Route path="/user_info" element={<ProtectedRoute requiredRole="all_roles"><UserInfo /></ProtectedRoute>} />
        <Route path="/" element={<LandingPage />} />
      </Route>
    </Routes>
  );
}

