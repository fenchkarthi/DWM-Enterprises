import React from 'react';
import { Layout } from 'antd';
import { Outlet } from 'react-router-dom';
import { Sidebar } from './Sidebar';
import { TopBar } from './TopBar';
import { ContextBar } from './ContextBar';

const { Content } = Layout;

export function AppShell() {
    return (
        <Layout style={{ height: '100vh', width: '100vw', overflow: 'hidden' }}>
            <Sidebar />
            <Layout style={{ display: 'flex', flexDirection: 'column', overflow: 'hidden' }}>
                <TopBar />
                <ContextBar />
                <Content style={{
                    flex: 1,
                    overflow: 'auto',
                    padding: '16px 20px',
                    background: '#F8FAFC',
                }}>
                    <Outlet />
                </Content>
            </Layout>
        </Layout>
    );
}
