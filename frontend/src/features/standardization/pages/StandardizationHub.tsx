import React, { useEffect, useState } from 'react';
import { Table, Tag, Typography, Layout, Space, Tabs } from 'antd';
import { BookOutlined, FileTextOutlined, BlockOutlined } from '@ant-design/icons';
import { useSOPs } from '../hooks/useStandardization';
import { UISOP } from '@/types';
import { useUIStore } from '@/stores/ui.store';

const { Text } = Typography;
const { Content } = Layout;

export function StandardizationHub() {
    const { setPageTitle } = useUIStore();
    const { data: sops, isLoading } = useSOPs();
    const [activeTab, setActiveTab] = useState<string>('all');

    useEffect(() => {
        setPageTitle('Standardization Hub');
    }, [setPageTitle]);

    const getFilteredData = () => {
        if (!sops) return [];
        if (activeTab === 'all') return sops;
        // Mock data type mapping (if we add PFCs later)
        return sops; // sops.filter(s => s.type === activeTab)
    };

    const columns = [
        {
            title: 'Doc Code',
            dataIndex: 'code',
            key: 'code',
            render: (text: string) => <Text type="secondary" code>{text}</Text>,
        },
        {
            title: 'Title',
            dataIndex: 'title',
            key: 'title',
            render: (text: string) => <Text strong>{text}</Text>,
        },
        {
            title: 'Type',
            key: 'type',
            render: () => <Tag color="geekblue">SOP</Tag>, // Hardcoded for now until schema supports PFC
        },
        {
            title: 'Process Ref',
            dataIndex: 'process_id', /* Note: in UI it looks better localized, but we use ID for now */
            key: 'process_id',
            render: (text: string) => <Tag>{text}</Tag>,
        },
        {
            title: 'Criticality',
            dataIndex: 'criticality',
            key: 'criticality',
            render: (crit: string) => {
                const colors: Record<string, string> = { LOW: 'green', MEDIUM: 'blue', HIGH: 'orange', CRITICAL: 'red' };
                return <Text style={{ color: colors[crit] || 'inherit', fontWeight: 500 }}>{crit}</Text>;
            },
        },
        {
            title: 'Status',
            dataIndex: 'status',
            key: 'status',
            render: (status: string) => {
                const colors: Record<string, string> = { DRAFT: 'default', SUBMITTED: 'processing', APPROVED: 'blue', EFFECTIVE: 'success', SUPERSEDED: 'error' };
                return <Tag color={colors[status] || 'default'}>{status}</Tag>;
            },
        },
    ];

    const tabItems = [
        { key: 'all', label: <Space><BookOutlined /> All Standards</Space> },
        { key: 'sop', label: <Space><FileTextOutlined /> SOP Library</Space> },
        { key: 'pfc', label: <Space><BlockOutlined /> Process Flow Charts</Space> },
    ];

    return (
        <Layout style={{ background: 'transparent', height: '100%' }}>
            <div style={{ marginBottom: 16 }}>
                <Tabs
                    activeKey={activeTab}
                    onChange={setActiveTab}
                    items={tabItems}
                    style={{ background: '#fff', padding: '0 16px', borderRadius: 8, border: '1px solid #f0f0f0' }}
                />
            </div>
            <Content style={{ background: '#fff', borderRadius: 8, padding: 16, border: '1px solid #f0f0f0', overflow: 'auto' }}>
                <Table
                    columns={columns}
                    dataSource={getFilteredData()}
                    rowKey="id"
                    loading={isLoading}
                    pagination={{ pageSize: 15 }}
                />
            </Content>
        </Layout>
    );
}
