import React, { useEffect } from 'react';
import { Table, Typography, Layout, Tag, Space } from 'antd';
import { useAuditHistory } from '../hooks/useAudit';
import { AuditLog } from '../services/audit.service';
import { useUIStore } from '@/stores/ui.store';
import { ClockCircleOutlined, UserOutlined } from '@ant-design/icons';

const { Text } = Typography;
const { Content } = Layout;

export function AuditHistory() {
    const { setPageTitle } = useUIStore();
    const { data: logs, isLoading } = useAuditHistory();

    useEffect(() => {
        setPageTitle('Audit History');
    }, [setPageTitle]);

    const columns = [
        {
            title: 'Timestamp',
            dataIndex: 'created_at',
            key: 'created_at',
            render: (text: string) => (
                <Space>
                    <ClockCircleOutlined style={{ color: '#8c8c8c' }} />
                    <Text type="secondary" style={{ fontSize: 13 }}>{new Date(text).toLocaleString()}</Text>
                </Space>
            ),
        },
        {
            title: 'Actor',
            dataIndex: 'actorName',
            key: 'actorName',
            render: (text: string) => (
                <Space>
                    <UserOutlined style={{ color: '#1677ff' }} />
                    <Text strong>{text}</Text>
                </Space>
            ),
        },
        {
            title: 'Action',
            dataIndex: 'action',
            key: 'action',
            render: (action: string) => {
                const colors: Record<string, string> = { CREATED: 'green', MODIFIED: 'blue', DELETED: 'red', APPROVED: 'purple' };
                return <Tag color={colors[action] || 'default'}>{action}</Tag>;
            },
        },
        {
            title: 'Entity Type',
            dataIndex: 'entity_type',
            key: 'entity_type',
            render: (text: string) => <Tag>{text}</Tag>,
        },
        {
            title: 'Entity ID',
            dataIndex: 'entity_id',
            key: 'entity_id',
            render: (text: string) => <Text code type="secondary">{text}</Text>,
        },
    ];

    return (
        <Layout style={{ background: 'transparent', height: '100%' }}>
            <Content style={{ background: '#fff', borderRadius: 8, padding: 16 }}>
                <Table
                    columns={columns}
                    dataSource={logs || []}
                    rowKey="event_id"
                    loading={isLoading}
                    pagination={{ pageSize: 15 }}
                />
            </Content>
        </Layout>
    );
}
