import { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { ShieldCheck, Lock, Mail } from 'lucide-react';
import { apiFetch } from '../api';

export default function LoginPage({ onLoginSuccess, showToast }) {
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [step, setStep] = useState('credentials'); // 'credentials' | 'mfa_setup' | 'mfa_verify'
  const [qrDataUri, setQrDataUri] = useState('');
  const [secret, setSecret] = useState('');
  const [code, setCode] = useState('');
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);
  const navigate = useNavigate();

  const handleLogin = async (e) => {
    e.preventDefault();
    if (loading) return;
    setError('');
    if (!email.trim() || !password) {
      setError('Email and password are required.');
      return;
    }
    setLoading(true);
    try {
      const res = await apiFetch('/api/auth/login', {
        method: 'POST',
        body: JSON.stringify({ email: email.trim(), password }),
      });
      if (res.status === 'mfa_setup_required') {
        const setup = await apiFetch('/api/auth/mfa/setup');
        setQrDataUri(setup.qr_data_uri);
        setSecret(setup.secret);
        setStep('mfa_setup');
      } else if (res.status === 'mfa_verify_required') {
        setStep('mfa_verify');
      } else {
        setStep('credentials');
        setError('Unexpected login response.');
      }
    } catch (err) {
      setStep('credentials');
      setQrDataUri('');
      setSecret('');
      setCode('');
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const handleMfaSubmit = async (e) => {
    e.preventDefault();
    if (loading) return;
    setError('');
    if (!/^\d{6}$/.test(code.trim())) {
      setError('Please enter a valid 6-digit authenticator code.');
      return;
    }
    setLoading(true);
    try {
      const endpoint = step === 'mfa_setup' ? '/api/auth/mfa/setup' : '/api/auth/mfa/verify';
      const res = await apiFetch(endpoint, {
        method: 'POST',
        body: JSON.stringify({ code: code.trim() }),
      });
      onLoginSuccess(res.user);
      showToast('Welcome back!');
      navigate('/dashboard');
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen flex items-center justify-center bg-slate-50 p-4">
      <div className="w-full max-w-md bg-white rounded-2xl shadow-sm border border-slate-200 p-8">
        <div className="flex items-center gap-2 text-blue-600 font-bold text-xl mb-2">
          <ShieldCheck className="h-6 w-6" />
          <span>ExpenseTracker</span>
        </div>
        <h1 className="text-2xl font-bold text-slate-900 mb-6">
          {step === 'credentials'
            ? 'Sign in to your account'
            : step === 'mfa_setup'
            ? 'Set up 2FA Authenticator'
            : 'Two-Factor Verification'}
        </h1>

        {error && (
          <div className="mb-4 rounded-lg bg-red-50 border border-red-200 px-3 py-2 text-sm text-red-700">
            {error}
          </div>
        )}

        {step === 'credentials' ? (
          <form onSubmit={handleLogin} className="space-y-4">
            <div>
              <label className="block text-sm font-medium text-slate-700 mb-1">Email</label>
              <div className="relative">
                <Mail className="h-4 w-4 text-slate-400 absolute left-3 top-3" />
                <input
                  type="email"
                  value={email}
                  onChange={(e) => setEmail(e.target.value)}
                  required
                  className="w-full rounded-lg border border-slate-300 pl-9 pr-3 py-2 text-sm focus:border-blue-500 focus:outline-none"
                />
              </div>
            </div>
            <div>
              <label className="block text-sm font-medium text-slate-700 mb-1">Password</label>
              <div className="relative">
                <Lock className="h-4 w-4 text-slate-400 absolute left-3 top-3" />
                <input
                  type="password"
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                  required
                  className="w-full rounded-lg border border-slate-300 pl-9 pr-3 py-2 text-sm focus:border-blue-500 focus:outline-none"
                />
              </div>
            </div>
            <button
              type="submit"
              disabled={loading}
              className="w-full rounded-lg bg-blue-600 py-2.5 text-sm font-semibold text-white hover:bg-blue-700 disabled:opacity-50"
            >
              {loading ? 'Checking...' : 'Continue to MFA'}
            </button>
            <p className="text-center text-sm text-slate-600 pt-2">
              Don&apos;t have an account?{' '}
              <Link to="/register" className="text-blue-600 font-medium hover:underline">
                Register
              </Link>
            </p>
          </form>
        ) : (
          <form onSubmit={handleMfaSubmit} className="space-y-4">
            {step === 'mfa_setup' && qrDataUri && (
              <div className="text-center space-y-2">
                <p className="text-sm text-slate-600">
                  Scan this QR code in Google or Microsoft Authenticator:
                </p>
                <img src={qrDataUri} alt="MFA QR Code" className="mx-auto w-44 h-44 rounded-lg border" />
                <p className="text-xs text-slate-500 break-all">
                  Manual key: <code className="bg-slate-100 px-1.5 py-0.5 rounded">{secret}</code>
                </p>
              </div>
            )}
            <div>
              <label className="block text-sm font-medium text-slate-700 mb-1">
                6-Digit Authenticator Code
              </label>
              <input
                type="text"
                inputMode="numeric"
                maxLength={6}
                value={code}
                onChange={(e) => setCode(e.target.value)}
                required
                placeholder="123456"
                className="w-full rounded-lg border border-slate-300 px-3 py-2 text-center text-lg tracking-widest focus:border-blue-500 focus:outline-none"
              />
            </div>
            <button
              type="submit"
              disabled={loading}
              className="w-full rounded-lg bg-blue-600 py-2.5 text-sm font-semibold text-white hover:bg-blue-700 disabled:opacity-50"
            >
              {loading ? 'Verifying...' : 'Verify & Sign In'}
            </button>
          </form>
        )}
      </div>
    </div>
  );
}
