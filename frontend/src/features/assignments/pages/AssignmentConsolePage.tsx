import React, { useEffect } from 'react';
import { Table, Tag, Typography, Badge, Layout, Avatar, Space } from 'antd';
import { UserOutlined } from '@ant-design/icons';
import { useAssignments } from '../hooks/useAssignments';
import { UIAssignment } from '@/types';
import { useUIStore } from '@/stores/ui.store';

const { Text } = Typography;
const { Content } = Layout;

export function AssignmentConsolePage() {
    const { setPageTitle } = useUIStore();
    const { data: assignments, isLoading } = useAssignments();

    useEffect(() => {
        setPageTitle('Assignment Console');
    }, [setPageTitle]);

    const columns = [
        {
            title: 'Person',
            key: 'personName',
            render: (record: UIAssignment) => (
                <Space>
                    <Avatar size="small" style={{ backgroundColor: '#1677ff' }} icon={<UserOutlined />} />
                    <Text strong>{record.personName || `Person ID: ${record.person_id}`}</Text>
                </Space>
            ),
        },
        {
            title: 'Position',
            dataIndex: 'positionName',
            key: 'positionName',
            render: (text: string, record: UIAssignment) => <Text strong type="secondary">{text || `Position ID: ${record.position_id}`}</Text>,
        },
        {
            title: 'Primary',
            dataIndex: 'is_primary',
            key: 'is_primary',
            render: (isPrimary: boolean) => isPrimary ? <Badge status="success" text="PRIMARY" /> : <Text type="secondary" style={{ fontSize: 12 }}>-</Text>,
        },
        {
            title: 'Effective Dates',
            key: 'dates',
            render: (record: UIAssignment) => (
                <Text type="secondary" style={{ fontSize: 12 }}>
                    {record.effective_from} to {record.effective_to || 'Present'}
                </Text>
            ),
        },
    ];

    return (
        <Layout style={{ background: 'transparent', height: '100%' }}>
            <Content style={{ background: '#fff', borderRadius: 8, padding: 16 }}>
                <Table
                    columns={columns}
                    dataSource={assignments || []}
                    rowKey="id"
                    loading={isLoading}
                    pagination={{ pageSize: 15 }}
                />
            </Content>
        </Layout>
    );
}
