import React from 'react';
import { Select, Space } from 'antd';
import { EnvironmentOutlined, BankOutlined, AppstoreOutlined, ClockCircleOutlined } from '@ant-design/icons';
import { useContextStore } from '@/stores/context.store';

type ContextItem = { id: string; name: string };

const SITES: ContextItem[] = [
    { id: 'org-site-chn', name: 'Chennai Site' },
    { id: 'org-site-mum', name: 'Mumbai Site' },
    { id: 'org-site-pun', name: 'Pune Site' },
];

const DEPTS: ContextItem[] = [
    { id: 'org-dept-asm', name: 'Assembly Department' },
    { id: 'org-dept-qc', name: 'Quality Control' },
    { id: 'org-dept-mnt', name: 'Maintenance' },
];

const LINES: ContextItem[] = [
    { id: 'org-line-1', name: 'Assembly Line 1' },
    { id: 'org-line-2', name: 'Assembly Line 2' },
];

const SHIFTS = ['Day', 'Night'];

export function ContextBar() {
    const ctx = useContextStore();

    return (
        <div style={{
            height: 36,
            background: '#F8FAFC',
            borderBottom: '1px solid #E2E8F0',
            display: 'flex',
            alignItems: 'center',
            padding: '0 20px',
            gap: 12,
            flexShrink: 0,
            fontSize: 12,
        }}>
            <span style={{ color: '#64748B', fontWeight: 500, marginRight: 4 }}>Context:</span>

            <Select
                size="small"
                value={ctx.siteId}
                onChange={(val) => {
                    const site = SITES.find(s => s.id === val);
                    if (site) ctx.setSite(site.id, site.name);
                }}
                options={SITES.map(s => ({ value: s.id, label: s.name }))}
                style={{ minWidth: 140 }}
                prefix={<EnvironmentOutlined style={{ color: '#94A3B8', fontSize: 12 }} />}
                variant="borderless"
            />

            <Select
                size="small"
                value={ctx.deptId}
                onChange={(val) => {
                    const d = DEPTS.find(s => s.id === val);
                    if (d) ctx.setDept(d.id, d.name);
                }}
                options={DEPTS.map(s => ({ value: s.id, label: s.name }))}
                style={{ minWidth: 160 }}
                disabled={!ctx.siteId}
                prefix={<BankOutlined style={{ color: '#94A3B8', fontSize: 12 }} />}
                variant="borderless"
            />

            <Select
                size="small"
                value={ctx.lineId}
                onChange={(val) => {
                    const l = LINES.find(s => s.id === val);
                    if (l) ctx.setLine(l.id, l.name);
                }}
                options={LINES.map(s => ({ value: s.id, label: s.name }))}
                style={{ minWidth: 140 }}
                disabled={!ctx.deptId}
                prefix={<AppstoreOutlined style={{ color: '#94A3B8', fontSize: 12 }} />}
                variant="borderless"
            />

            <div style={{ flex: 1 }} />

            <Select
                size="small"
                value={ctx.shift}
                onChange={(val) => ctx.setShift(val)}
                options={SHIFTS.map(s => ({ value: s, label: s }))}
                style={{ minWidth: 80 }}
                prefix={<ClockCircleOutlined style={{ color: '#94A3B8', fontSize: 12 }} />}
                variant="borderless"
            />
        </div>
    );
}
