import React from 'react';
import { Layout, Input, Badge, Button, Avatar as AntAvatar, Dropdown, Space } from 'antd';
import { SearchOutlined, BellOutlined, CheckSquareOutlined, UserOutlined } from '@ant-design/icons';
import { useNavigate } from 'react-router-dom';
import { useAuthStore } from '@/stores/auth.store';
import { useUIStore } from '@/stores/ui.store';

const { Header } = Layout;

export function TopBar() {
    const { user, logout } = useAuthStore();
    const { pageTitle } = useUIStore();
    const navigate = useNavigate();

    const userMenu = {
        items: [
            { key: 'profile', label: 'My Profile' },
            { key: 'settings', label: 'Settings' },
            { type: 'divider' as const },
            {
                key: 'logout', label: 'Logout', danger: true, onClick: () => {
                    logout();
                    navigate('/login');
                }
            }
        ]
    };

    return (
        <Header style={{
            background: '#fff',
            borderBottom: '1px solid #E2E8F0',
            padding: '0 20px',
            height: 52,
            lineHeight: '52px',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'space-between',
            position: 'sticky',
            top: 0,
            zIndex: 10,
            boxShadow: '0 1px 2px 0 rgba(0,0,0,0.03)',
        }}>
            {/* Page Title */}
            <h1 style={{
                fontSize: 22,
                fontWeight: 600,
                color: '#0f172a',
                margin: 0,
                lineHeight: '52px',
            }}>
                {pageTitle}
            </h1>

            {/* Right Actions */}
            <div style={{ display: 'flex', alignItems: 'center', gap: 16 }}>
                {/* Search */}
                <Input
                    placeholder="Search processes, people..."
                    prefix={<SearchOutlined style={{ color: '#94A3B8' }} />}
                    style={{ width: 260, borderRadius: 6, background: '#F8FAFC', border: '1px solid #E2E8F0' }}
                    size="middle"
                />

                {/* Approvals Button */}
                <Button
                    type="primary"
                    icon={<CheckSquareOutlined />}
                    onClick={() => navigate('/approvals')}
                    style={{ borderRadius: 6, fontWeight: 500, fontSize: 13 }}
                >
                    6 Approvals
                </Button>

                {/* Notification Bell */}
                <Badge count={3} size="small">
                    <Button
                        type="text"
                        icon={<BellOutlined style={{ fontSize: 18, color: '#64748b' }} />}
                        onClick={() => navigate('/notifications')}
                    />
                </Badge>

                <div style={{ width: 1, height: 24, background: '#E2E8F0' }} />

                {/* User Profile */}
                <Dropdown menu={userMenu} placement="bottomRight" trigger={['click']}>
                    <div style={{
                        display: 'flex',
                        alignItems: 'center',
                        gap: 10,
                        cursor: 'pointer',
                        padding: '4px 8px',
                        borderRadius: 6,
                    }}>
                        <div style={{ textAlign: 'right', lineHeight: 1.3 }}>
                            <div style={{ fontSize: 13, fontWeight: 500, color: '#0f172a' }}>{user?.username || 'Ravi Kumar'}</div>
                            <div style={{ fontSize: 11, color: '#94A3B8' }}>{user?.role || 'Process Owner'}</div>
                        </div>
                        <AntAvatar
                            size={32}
                            style={{ backgroundColor: '#2563EB', fontWeight: 600 }}
                        >
                            {user?.username?.[0]?.toUpperCase() || 'RK'}
                        </AntAvatar>
                    </div>
                </Dropdown>
            </div>
        </Header>
    );
}
