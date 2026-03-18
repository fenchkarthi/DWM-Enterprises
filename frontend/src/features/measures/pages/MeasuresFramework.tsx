import React, { useEffect } from 'react';
import { Table, Typography, Layout, Tag } from 'antd';
import { useMeasures } from '../hooks/useMeasures';
import { UIMeasure } from '@/types';
import { useUIStore } from '@/stores/ui.store';

const { Text } = Typography;
const { Content } = Layout;

export function MeasuresFramework() {
    const { setPageTitle } = useUIStore();
    const { data: measures, isLoading } = useMeasures();

    useEffect(() => {
        setPageTitle('Measures Framework');
    }, [setPageTitle]);

    const columns = [
        {
            title: 'Code',
            dataIndex: 'code',
            key: 'code',
            render: (text: string) => <Text type="secondary" code>{text}</Text>,
        },
        {
            title: 'Measure Name',
            dataIndex: 'name',
            key: 'name',
            render: (text: string) => <Text strong>{text}</Text>,
        },
        {
            title: 'Type',
            dataIndex: 'type',
            key: 'type',
            render: (type: string) => <Tag color="volcano">{type || 'KPI'}</Tag>,
        },
        {
            title: 'Unit',
            dataIndex: 'unit',
            key: 'unit',
            render: (text: string) => <Text type="secondary">{text}</Text>,
        },
        {
            title: 'Target Value',
            dataIndex: 'target_value',
            key: 'target_value',
            render: (text: string) => <Text strong style={{ color: '#52c41a' }}>{text}</Text>,
        },
    ];

    return (
        <Layout style={{ background: 'transparent', height: '100%' }}>
            <Content style={{ background: '#fff', borderRadius: 8, padding: 16 }}>
                <Table
                    columns={columns}
                    dataSource={measures || []}
                    rowKey="id"
                    loading={isLoading}
                    pagination={{ pageSize: 15 }}
                />
            </Content>
        </Layout>
    );
}
