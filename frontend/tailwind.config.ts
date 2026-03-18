import type { Config } from 'tailwindcss'

const config: Config = {
    content: [
        './index.html',
        './src/**/*.{ts,tsx,js,jsx}',
    ],
    theme: {
        extend: {
            colors: {
                // Sidebar (always dark, same in light and dark mode)
                sidebar: {
                    bg: '#0F172A',
                    hover: '#1E293B',
                    active: '#1E3A5F',
                    border: '#1E293B',
                    text: '#94A3B8',
                    textActive: '#F1F5F9',
                    section: '#475569',
                },
                // Main content
                page: '#F8FAFC',
                card: '#FFFFFF',
                border: '#E2E8F0',
                borderHover: '#CBD5E1',
                // Brand / Primary
                primary: '#2563EB',
                primaryHover: '#1D4ED8',
                // Status badges
                status: {
                    effective: { bg: '#ECFDF5', text: '#065F46', border: '#A7F3D0' },
                    submitted: { bg: '#EFF6FF', text: '#1D4ED8', border: '#BFDBFE' },
                    underReview: { bg: '#FFFBEB', text: '#92400E', border: '#FDE68A' },
                    approved: { bg: '#F0FDF4', text: '#166534', border: '#BBF7D0' },
                    draft: { bg: '#F8FAFC', text: '#475569', border: '#CBD5E1' },
                    superseded: { bg: '#FFF7ED', text: '#C2410C', border: '#FED7AA' },
                    retired: { bg: '#FEF2F2', text: '#991B1B', border: '#FECACA' },
                    active: { bg: '#ECFDF5', text: '#065F46', border: '#A7F3D0' },
                    inactive: { bg: '#F8FAFC', text: '#64748B', border: '#E2E8F0' },
                    expiring: { bg: '#FFFBEB', text: '#92400E', border: '#FDE68A' },
                    onLeave: { bg: '#F5F3FF', text: '#6D28D9', border: '#DDD6FE' },
                },
                // Object types
                type: {
                    sop: { bg: '#EFF6FF', text: '#1D4ED8' },
                    pfc: { bg: '#EFF6FF', text: '#1D4ED8' },
                    rolesheet: { bg: '#FDF4FF', text: '#7E22CE' },
                    measure: { bg: '#F0FDF4', text: '#166534' },
                    process: { bg: '#F0FDF4', text: '#166534' },
                    position: { bg: '#EFF6FF', text: '#1D4ED8' },
                    assignment: { bg: '#FFF7ED', text: '#C2410C' },
                    person: { bg: '#F0FDF4', text: '#166534' },
                    kpi: { bg: '#EFF6FF', text: '#1D4ED8' },
                    mp: { bg: '#F0FDFA', text: '#0F766E' },
                    mop: { bg: '#F5F3FF', text: '#6D28D9' },
                    cp: { bg: '#FFF7ED', text: '#C2410C' },
                    gap: { bg: '#FFFBEB', text: '#92400E' },
                },
                // Action verbs
                action: {
                    approved: '#16A34A',
                    created: '#2563EB',
                    updated: '#D97706',
                    published: '#0891B2',
                    linked: '#7C3AED',
                    resolved: '#16A34A',
                    submitted: '#2563EB',
                    rejected: '#DC2626',
                    deactivated: '#64748B',
                    versionCreated: '#2563EB',
                },
                criticality: {
                    critical: '#DC2626',
                    high: '#D97706',
                    medium: '#2563EB',
                    low: '#16A34A',
                },
                resolution: {
                    resolved: { text: '#16A34A', dot: '#22C55E' },
                    notResolved: { text: '#D97706', dot: '#F59E0B' },
                    gap: { text: '#DC2626', dot: '#EF4444' },
                    invalidCtx: { text: '#7C3AED', dot: '#8B5CF6' },
                },
                // shadcn defaults
                background: 'hsl(var(--background))',
                foreground: 'hsl(var(--foreground))',
                secondary: { DEFAULT: 'hsl(var(--secondary))', foreground: 'hsl(var(--secondary-foreground))' },
                destructive: { DEFAULT: 'hsl(var(--destructive))', foreground: 'hsl(var(--destructive-foreground))' },
                muted: { DEFAULT: 'hsl(var(--muted))', foreground: 'hsl(var(--muted-foreground))' },
                accent: { DEFAULT: 'hsl(var(--accent))', foreground: 'hsl(var(--accent-foreground))' },
                popover: { DEFAULT: 'hsl(var(--popover))', foreground: 'hsl(var(--popover-foreground))' },
            },
            fontFamily: {
                sans: ['Inter', 'sans-serif'],
                mono: ['JetBrains Mono', 'monospace'],
            },
        },
    },
    plugins: [],
}

export default config
