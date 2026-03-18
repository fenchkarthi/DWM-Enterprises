import React, { useState } from 'react';
import { useAuthStore } from '@/stores/auth.store';
import { useNavigate } from 'react-router-dom';
import { notification } from 'antd';
import { Eye, EyeOff, Lock, Mail } from 'lucide-react';
import { USE_MOCK } from '@/services/api/client';

/* ─── DWM Logo Icon (grid of 4 squares) ─── */
function DwmLogo({ size = 20, color = 'white' }: { size?: number; color?: string }) {
    const gap = size * 0.1;
    const sq = (size - gap) / 2;
    return (
        <svg width={size} height={size} viewBox={`0 0 ${size} ${size}`} fill="none">
            <rect x={0} y={0} width={sq} height={sq} rx={sq * 0.2} fill={color} />
            <rect x={sq + gap} y={0} width={sq} height={sq} rx={sq * 0.2} fill={color} />
            <rect x={0} y={sq + gap} width={sq} height={sq} rx={sq * 0.2} fill={color} />
            <rect x={sq + gap} y={sq + gap} width={sq} height={sq} rx={sq * 0.2} fill={color} />
        </svg>
    );
}

/* ─── Inline mini dashboard mockup (SVG) ─── */
function DashboardMockup() {
    return (
        <div style={{ position: 'relative', width: '100%', maxWidth: 540, margin: '0 auto' }}>
            {/* Back card */}
            <div style={{
                position: 'absolute', top: -20, left: 40, right: -40,
                background: 'rgba(255,255,255,0.12)', backdropFilter: 'blur(4px)',
                borderRadius: 16, height: 180, transform: 'rotate(3deg)',
                border: '1px solid rgba(255,255,255,0.15)',
            }} />
            {/* Middle card */}
            <div style={{
                position: 'absolute', top: -10, left: 20, right: -20,
                background: 'rgba(255,255,255,0.16)', backdropFilter: 'blur(4px)',
                borderRadius: 16, height: 180, transform: 'rotate(1.5deg)',
                border: '1px solid rgba(255,255,255,0.2)',
            }} />
            {/* Front card — Monthly Revenue */}
            <div style={{
                position: 'relative', background: 'white', borderRadius: 16,
                padding: '20px 24px', boxShadow: '0 20px 60px rgba(0,0,0,0.3)',
                zIndex: 3,
            }}>
                <p style={{ margin: 0, fontSize: 11, color: '#64748b', fontWeight: 600, letterSpacing: '0.05em', textTransform: 'uppercase' }}>
                    Monthly Revenue Breakdown
                </p>
                <p style={{ margin: '8px 0 4px', fontSize: 26, fontWeight: 800, color: '#0f172a' }}>$145,200</p>
                <div style={{ display: 'flex', gap: 8, alignItems: 'flex-end', marginTop: 12, height: 60 }}>
                    {[40, 55, 35, 70, 50, 80, 60].map((h, i) => (
                        <div key={i} style={{
                            flex: 1, background: i === 5 ? '#14b8a6' : '#e2e8f0',
                            borderRadius: 4, height: `${h}%`,
                        }} />
                    ))}
                </div>
                <div style={{ display: 'flex', gap: 12, marginTop: 12 }}>
                    {['Subscriptions', 'One-Time', 'Other'].map((l, i) => (
                        <div key={l} style={{ display: 'flex', alignItems: 'center', gap: 4 }}>
                            <div style={{ width: 8, height: 8, borderRadius: '50%', background: ['#14b8a6', '#6366f1', '#f59e0b'][i] }} />
                            <span style={{ fontSize: 9, color: '#64748b' }}>{l}</span>
                        </div>
                    ))}
                </div>
            </div>

            {/* User Growth card — top right overlay */}
            <div style={{
                position: 'absolute', top: -50, right: -30,
                background: 'white', borderRadius: 12,
                padding: '14px 16px', boxShadow: '0 12px 40px rgba(0,0,0,0.25)',
                minWidth: 150, zIndex: 4,
            }}>
                <p style={{ margin: 0, fontSize: 10, color: '#64748b', fontWeight: 600 }}>User Growth</p>
                <p style={{ margin: '2px 0 0', fontSize: 11, color: '#94a3b8' }}>Weekly New Users</p>
                <div style={{ display: 'flex', gap: 4, alignItems: 'flex-end', marginTop: 8, height: 40 }}>
                    {[30, 55, 40, 70, 50, 80, 65].map((h, i) => (
                        <div key={i} style={{
                            flex: 1, background: '#6366f1',
                            borderRadius: 3, height: `${h}%`, opacity: i === 5 ? 1 : 0.5,
                        }} />
                    ))}
                </div>
            </div>

            {/* Project Activity card — bottom right overlay */}
            <div style={{
                position: 'absolute', bottom: -30, right: -20,
                background: 'white', borderRadius: 12,
                padding: '14px 16px', boxShadow: '0 12px 40px rgba(0,0,0,0.25)',
                minWidth: 180, zIndex: 4,
            }}>
                <p style={{ margin: 0, fontSize: 10, color: '#64748b', fontWeight: 600, marginBottom: 8 }}>Project Activity</p>
                {['Web Redesign', 'Marketing App', 'CRM Tool'].map((name, i) => (
                    <div key={name} style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: 6 }}>
                        <span style={{ fontSize: 9, color: '#334155' }}>{name}</span>
                        <span style={{
                            fontSize: 8, padding: '2px 6px', borderRadius: 4,
                            background: ['#dcfce7', '#fef9c3', '#fee2e2'][i],
                            color: ['#16a34a', '#ca8a04', '#dc2626'][i],
                            fontWeight: 600,
                        }}>
                            {['Completing', 'In Progress', 'Review'][i]}
                        </span>
                    </div>
                ))}
            </div>
        </div>
    );
}

export function LoginPage() {
    const navigate = useNavigate();
    const { login } = useAuthStore();
    const [email, setEmail] = useState('');
    const [password, setPassword] = useState('');
    const [showPassword, setShowPassword] = useState(false);
    const [isLoading, setIsLoading] = useState(false);

    const handleLogin = async (e: React.FormEvent) => {
        e.preventDefault();
        try {
            setIsLoading(true);
            const tenantId = import.meta.env.VITE_TENANT_ID || '00000000-0000-0000-0000-000000000001';
            await login({ email, password }, tenantId);
            navigate('/');
        } catch (error: any) {
            notification.error({ message: 'Login Failed', description: error.message || 'Invalid credentials' });
        } finally {
            setIsLoading(false);
        }
    };

    return (
        <div style={{
            minHeight: '100vh', display: 'flex', fontFamily: "'Inter', 'Segoe UI', sans-serif",
            background: '#f8fafc',
        }}>
            {/* ── Left Panel ── */}
            <div style={{
                flex: '0 0 460px', maxWidth: 460,
                display: 'flex', flexDirection: 'column',
                padding: '40px 48px',
                background: '#ffffff',
            }}>
                {/* Logo */}
                <div style={{ display: 'flex', alignItems: 'center', gap: 10, marginBottom: 56 }}>
                    <div style={{
                        width: 36, height: 36, background: '#0d9488', borderRadius: 8,
                        display: 'flex', alignItems: 'center', justifyContent: 'center',
                    }}>
                        <DwmLogo size={20} color="white" />
                    </div>
                    <span style={{ fontSize: 16, fontWeight: 700, color: '#0f172a', letterSpacing: '-0.01em' }}>DWM</span>
                </div>

                {/* Welcome text */}
                <div style={{ marginBottom: 36 }}>
                    <h1 style={{ margin: 0, fontSize: 26, fontWeight: 800, color: '#0f172a', lineHeight: 1.2 }}>
                        Welcome to DWM
                    </h1>
                    <p style={{ margin: '10px 0 0', fontSize: 14, color: '#64748b', lineHeight: 1.6 }}>
                        Start your experience with DWM by signing in to your account.
                    </p>
                </div>

                {/* Form */}
                <form onSubmit={handleLogin} style={{ display: 'flex', flexDirection: 'column', gap: 20 }}>
                    {/* Username / Email */}
                    <div>
                        <label style={{ display: 'block', fontSize: 13, fontWeight: 600, color: '#374151', marginBottom: 6 }}>
                            Username <span style={{ color: '#ef4444' }}>*</span>
                        </label>
                        <div style={{ position: 'relative' }}>
                            <Mail size={16} style={{
                                position: 'absolute', left: 14, top: '50%', transform: 'translateY(-50%)',
                                color: '#94a3b8',
                            }} />
                            <input
                                type="text"
                                placeholder="Adminuser"
                                value={email}
                                onChange={e => setEmail(e.target.value)}
                                required
                                style={{
                                    width: '100%', boxSizing: 'border-box',
                                    padding: '12px 14px 12px 42px',
                                    border: '1.5px solid #e2e8f0', borderRadius: 10,
                                    fontSize: 14, color: '#0f172a', background: '#f8fafc',
                                    outline: 'none', transition: 'border-color 0.2s',
                                }}
                                onFocus={e => (e.target.style.borderColor = '#0d9488')}
                                onBlur={e => (e.target.style.borderColor = '#e2e8f0')}
                            />
                        </div>
                    </div>

                    {/* Password */}
                    <div>
                        <label style={{ display: 'block', fontSize: 13, fontWeight: 600, color: '#374151', marginBottom: 6 }}>
                            Password <span style={{ color: '#ef4444' }}>*</span>
                        </label>
                        <div style={{ position: 'relative' }}>
                            <Lock size={16} style={{
                                position: 'absolute', left: 14, top: '50%', transform: 'translateY(-50%)',
                                color: '#94a3b8',
                            }} />
                            <input
                                type={showPassword ? 'text' : 'password'}
                                placeholder="••••••••"
                                value={password}
                                onChange={e => setPassword(e.target.value)}
                                required
                                style={{
                                    width: '100%', boxSizing: 'border-box',
                                    padding: '12px 42px 12px 42px',
                                    border: '1.5px solid #e2e8f0', borderRadius: 10,
                                    fontSize: 14, color: '#0f172a', background: '#f8fafc',
                                    outline: 'none', transition: 'border-color 0.2s',
                                }}
                                onFocus={e => (e.target.style.borderColor = '#0d9488')}
                                onBlur={e => (e.target.style.borderColor = '#e2e8f0')}
                            />
                            <button
                                type="button"
                                onClick={() => setShowPassword(v => !v)}
                                style={{
                                    position: 'absolute', right: 14, top: '50%', transform: 'translateY(-50%)',
                                    background: 'none', border: 'none', cursor: 'pointer',
                                    color: '#94a3b8', padding: 0, display: 'flex', alignItems: 'center',
                                }}
                            >
                                {showPassword ? <EyeOff size={16} /> : <Eye size={16} />}
                            </button>
                        </div>
                    </div>

                    {USE_MOCK && (
                        <div style={{
                            background: '#eff6ff', color: '#1d4ed8', fontSize: 12,
                            padding: '10px 14px', borderRadius: 8, border: '1px solid #bfdbfe',
                        }}>
                            <strong>Mock Mode Active.</strong> Pre-filled with demo user.
                        </div>
                    )}

                    {/* Sign In button */}
                    <button
                        type="submit"
                        disabled={isLoading}
                        style={{
                            width: '100%', padding: '13px',
                            background: isLoading ? '#5eead4' : '#0d9488',
                            color: '#fff', border: 'none', borderRadius: 10,
                            fontSize: 15, fontWeight: 700, cursor: isLoading ? 'not-allowed' : 'pointer',
                            transition: 'background 0.2s, transform 0.1s',
                            letterSpacing: '0.01em',
                        }}
                        onMouseEnter={e => { if (!isLoading) (e.currentTarget.style.background = '#0f766e'); }}
                        onMouseLeave={e => { if (!isLoading) (e.currentTarget.style.background = '#0d9488'); }}
                        onMouseDown={e => { if (!isLoading) (e.currentTarget.style.transform = 'scale(0.98)'); }}
                        onMouseUp={e => { (e.currentTarget.style.transform = 'scale(1)'); }}
                    >
                        {isLoading ? 'Signing in…' : 'Sign In'}
                    </button>
                </form>

                {/* Footer */}
                <div style={{ marginTop: 'auto', paddingTop: 40, fontSize: 12, color: '#94a3b8', textAlign: 'center' }}>
                    Copyright : DWM, All Rights Reserved &nbsp;
                    <a href="#" style={{ color: '#0d9488', textDecoration: 'none' }}>Term &amp; Condition</a>
                    {' | '}
                    <a href="#" style={{ color: '#0d9488', textDecoration: 'none' }}>Privacy &amp; Policy</a>
                </div>
            </div>

            {/* ── Right Panel ── */}
            <div style={{
                flex: 1,
                background: 'linear-gradient(145deg, #134e4a 0%, #0f3d39 40%, #0a2e2a 100%)',
                display: 'flex', flexDirection: 'column',
                alignItems: 'center', justifyContent: 'center',
                padding: '60px 80px',
                position: 'relative', overflow: 'hidden',
            }}>
                {/* Subtle background glow */}
                <div style={{
                    position: 'absolute', top: '20%', left: '30%',
                    width: 400, height: 400,
                    background: 'radial-gradient(circle, rgba(20,184,166,0.15) 0%, transparent 70%)',
                    pointerEvents: 'none',
                }} />

                {/* Dashboard Mockup */}
                <div style={{ width: '100%', maxWidth: 520, marginBottom: 56, paddingBottom: 40 }}>
                    <DashboardMockup />
                </div>

                {/* Logo icon */}
                <div style={{
                    width: 52, height: 52, background: '#0d9488', borderRadius: 14,
                    display: 'flex', alignItems: 'center', justifyContent: 'center',
                    marginBottom: 24, boxShadow: '0 0 0 8px rgba(13,148,136,0.15)',
                }}>
                    <DwmLogo size={26} color="white" />
                </div>

                {/* Tagline */}
                <h2 style={{
                    margin: 0, textAlign: 'center',
                    fontSize: 26, fontWeight: 800, color: '#ffffff',
                    lineHeight: 1.3, maxWidth: 380,
                }}>
                    A Unified Hub for Smarter{' '}
                    <span style={{ color: '#2dd4bf' }}>Work Management</span>
                </h2>

                <p style={{
                    marginTop: 16, textAlign: 'center',
                    fontSize: 14, color: '#99f6e4', lineHeight: 1.7,
                    maxWidth: 360, opacity: 0.85,
                }}>
                    DWM empowers you with a unified management command
                    center — delivering deep insights and a 360° view of your
                    entire organization.
                </p>
            </div>
        </div>
    );
}