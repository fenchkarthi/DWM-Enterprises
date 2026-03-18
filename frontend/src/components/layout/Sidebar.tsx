import React, { useMemo } from 'react';
import { Layout, Menu, type MenuProps } from 'antd';
import { useNavigate, useLocation } from 'react-router-dom';
import { useUIStore } from '@/stores/ui.store';
import {
    ApartmentOutlined,
    DashboardOutlined,
    TeamOutlined,
    LinkOutlined,
    NodeIndexOutlined,
    BookOutlined,
    AimOutlined,
    CheckSquareOutlined,
    BellOutlined,
    HistoryOutlined,
    SettingOutlined,
    SafetyCertificateOutlined,
    UserOutlined
} from '@ant-design/icons';

const { Sider } = Layout;

export function Sidebar() {
    const { sidebarCollapsed, toggleSidebar } = useUIStore();
    const navigate = useNavigate();
    const location = useLocation();

    const items = useMemo(() => [
        { key: '/', icon: <DashboardOutlined />, label: 'Dashboard' },
        {
            key: 'org-group',
            label: 'ORGANIZATION',
            type: 'group',
            children: [
                { key: '/organization', icon: <ApartmentOutlined />, label: 'Org Units' },
                { key: '/positions', icon: <AimOutlined />, label: 'Positions' },
                { key: '/role-sheets', icon: <SafetyCertificateOutlined />, label: 'Role Sheets' },
                { key: '/people', icon: <TeamOutlined />, label: 'People' },
                { key: '/assignments', icon: <LinkOutlined />, label: 'Assignments' },
            ]
        },
        {
            key: 'standards-group',
            label: 'STANDARDS',
            type: 'group',
            children: [
                { key: '/processes', icon: <NodeIndexOutlined />, label: 'Processes' },
                { key: '/standards', icon: <BookOutlined />, label: 'Standardization Hub' },
                { key: '/measures', icon: <AimOutlined />, label: 'Measures' },
            ]
        },
        {
            key: 'gov-group',
            label: 'GOVERNANCE',
            type: 'group',
            children: [
                { key: '/approvals', icon: <CheckSquareOutlined />, label: 'Approvals' },
                { key: '/notifications', icon: <BellOutlined />, label: 'Notifications' },
                { key: '/audit', icon: <HistoryOutlined />, label: 'Audit History' },
            ]
        },
        {
            key: 'sys-group',
            label: 'SYSTEM',
            type: 'group',
            children: [
                { key: '/admin', icon: <SettingOutlined />, label: 'Administration' },
            ]
        }
    ], []) as MenuProps['items'];

    const activeKey = location.pathname === '/'
        ? '/'
        : `/${location.pathname.split('/')[1]}`;

    return (
        <Sider
            theme="dark"
            collapsible
            collapsed={sidebarCollapsed}
            onCollapse={toggleSidebar}
            width={240}
            collapsedWidth={56}
            style={{
                overflow: 'auto',
                height: '100vh',
                background: '#0F172A',
                borderRight: '1px solid #1E293B',
            }}
        >
            {/* Logo */}
            <div style={{
                height: 52,
                display: 'flex',
                alignItems: 'center',
                padding: '0 16px',
                borderBottom: '1px solid #1E293B',
                gap: 12,
            }}>
                <div style={{
                    width: 28,
                    height: 28,
                    borderRadius: 6,
                    background: '#2563EB',
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'center',
                    flexShrink: 0,
                }}>
                    <span style={{ color: '#fff', fontWeight: 700, fontSize: 14 }}>D</span>
                </div>
                {!sidebarCollapsed && (
                    <div style={{ display: 'flex', flexDirection: 'column' }}>
                        <span style={{ color: '#F1F5F9', fontWeight: 600, fontSize: 14, lineHeight: 1.2 }}>DWM Platform</span>
                        <span style={{ color: '#94A3B8', fontSize: 10, letterSpacing: '0.05em' }}>DAILY WORK MGMT</span>
                    </div>
                )}
            </div>

            <Menu
                theme="dark"
                mode="inline"
                selectedKeys={[activeKey]}
                onClick={({ key }) => navigate(key)}
                items={items}
                style={{
                    borderRight: 0,
                    paddingTop: 8,
                    background: '#0F172A',
                }}
            />

            {/* User profile at bottom */}
            {!sidebarCollapsed && (
                <div style={{
                    position: 'absolute',
                    bottom: 48,
                    left: 0,
                    right: 0,
                    padding: '12px 16px',
                    borderTop: '1px solid #1E293B',
                    display: 'flex',
                    alignItems: 'center',
                    gap: 10,
                }}>
                    <div style={{
                        width: 32,
                        height: 32,
                        borderRadius: '50%',
                        background: '#2563EB',
                        display: 'flex',
                        alignItems: 'center',
                        justifyContent: 'center',
                        color: '#fff',
                        fontSize: 13,
                        fontWeight: 600,
                    }}>RK</div>
                    <div>
                        <div style={{ color: '#F1F5F9', fontSize: 13, fontWeight: 500 }}>Ravi Kumar</div>
                        <div style={{ color: '#94A3B8', fontSize: 11 }}>Process Owner</div>
                    </div>
                </div>
            )}
        </Sider>
    );
}
