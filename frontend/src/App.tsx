import React from 'react';
import { BrowserRouter, Navigate, Route, Routes } from 'react-router-dom';
import { AuthProvider, useAuth } from './store/authContext';
import { LanguageProvider } from './store/languageContext';
import { ToastProvider } from './components/ToastProvider';
import { DashboardLayout } from './layouts/DashboardLayout';
import { LandingPage } from './pages/LandingPage';
import { LoginPage, RegisterPage, ForgotPasswordPage } from './pages/AuthPages';
import { OverviewPage } from './pages/OverviewPage';
import { DetectPestPage } from './pages/DetectPestPage';
import { LiveCameraPage } from './pages/LiveCameraPage';
import { HistoryPage } from './pages/HistoryPage';
import { PestLibraryPage } from './pages/PestLibraryPage';
import { TreatmentPage } from './pages/TreatmentPage';
import { AssistantPage } from './pages/AssistantPage';
import { ExpertPage } from './pages/ExpertPage';
import { DevicesPage } from './pages/DevicesPage';
import { ModelPerformancePage } from './pages/ModelPerformancePage';
import { CropsPage, ReportsPage, SettingsPage } from './pages/CropsAndOtherPages';
import { Navbar } from './components/Navbar';

const ProtectedRoute: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const { user, loading } = useAuth();
  if (loading) return <div className="flex min-h-screen items-center justify-center text-sm">Loading AgroShield AI...</div>;
  if (!user) return <Navigate to="/login" replace />;
  return <>{children}</>;
};

const PublicLibraryWrapper: React.FC = () => (
  <div className="min-h-screen bg-[#F8FAF7] dark:bg-slate-950">
    <Navbar />
    <div className="mx-auto max-w-7xl px-4 py-8 sm:px-6 lg:px-8">
      <h1 className="mb-6 text-2xl font-bold">Pest Encyclopedia &amp; Beneficial Insects</h1>
      <PestLibraryPage />
    </div>
  </div>
);

export function App() {
  return (
    <LanguageProvider>
      <AuthProvider>
        <ToastProvider>
          <BrowserRouter>
          <Routes>
            <Route path="/" element={<LandingPage />} />
            <Route path="/pest-library" element={<PublicLibraryWrapper />} />
            <Route path="/login" element={<LoginPage />} />
            <Route path="/register" element={<RegisterPage />} />
            <Route path="/forgot-password" element={<ForgotPasswordPage />} />

            <Route
              path="/dashboard"
              element={
                <ProtectedRoute>
                  <DashboardLayout />
                </ProtectedRoute>
              }
            >
              <Route index element={<OverviewPage />} />
              <Route path="detect" element={<DetectPestPage />} />
              <Route path="live-camera" element={<LiveCameraPage />} />
              <Route path="history" element={<HistoryPage />} />
              <Route path="library" element={<PestLibraryPage />} />
              <Route path="crops" element={<CropsPage />} />
              <Route path="treatments" element={<TreatmentPage />} />
              <Route path="assistant" element={<AssistantPage />} />
              <Route path="expert" element={<ExpertPage />} />
              <Route path="devices" element={<DevicesPage />} />
              <Route path="analytics" element={<OverviewPage />} />
              <Route path="model-performance" element={<ModelPerformancePage />} />
              <Route path="reports" element={<ReportsPage />} />
              <Route path="settings" element={<SettingsPage />} />
            </Route>
          </Routes>
        </BrowserRouter>
      </ToastProvider>
    </AuthProvider>
    </LanguageProvider>
  );
}

export default App;
