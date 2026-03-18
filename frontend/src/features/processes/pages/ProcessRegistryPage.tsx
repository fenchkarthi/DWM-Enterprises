import React, { useEffect, useState } from 'react';
import { Table, Tag, Typography, Drawer, Descriptions, Badge, Layout } from 'antd';
import { useProcesses } from '../hooks/useProcesses';
import { UIProcess } from '@/types';
import { useUIStore } from '@/stores/ui.store';

const { Title, Text } = Typography;
const { Content } = Layout;

export function ProcessRegistryPage() {
    const { setPageTitle } = useUIStore();
    const { data: processes, isLoading } = useProcesses();
    const [selectedProcess, setSelectedProcess] = useState<UIProcess | null>(null);

    useEffect(() => {
        setPageTitle('Process Registry');
    }, [setPageTitle]);

    const columns = [
        {
            title: 'Code',
            dataIndex: 'code',
            key: 'code',
            render: (text: string) => <Text type="secondary" code>{text}</Text>,
        },
        {
            title: 'Process Name',
            dataIndex: 'name',
            key: 'name',
            render: (text: string) => <Text strong>{text}</Text>,
        },
        {
            title: 'Process Owner',
            dataIndex: 'ownerName',
            key: 'ownerName',
        },
        {
            title: 'Version',
            dataIndex: 'version_no',
            key: 'version_no',
            render: (version: number) => <Tag color="blue">v{version}</Tag>,
        },
        {
            title: 'Status',
            dataIndex: 'status',
            key: 'status',
            render: (status: string) => {
                const colors: Record<string, string> = { DRAFT: 'default', APPROVED: 'blue', EFFECTIVE: 'success', SUBMITTED: 'warning' };
                return <Badge status={(colors[status] as any) || 'default'} text={status} />;
            },
        },
    ];

    return (
        <Layout style={{ background: 'transparent', height: '100%' }}>
            <Content style={{ background: '#fff', borderRadius: 8, padding: 16 }}>
                <Table
                    columns={columns}
                    dataSource={processes || []}
                    rowKey="id"
                    loading={isLoading}
                    pagination={{ pageSize: 15 }}
                    onRow={(record) => ({
                        onClick: () => setSelectedProcess(record),
                        style: { cursor: 'pointer' }
                    })}
                />
            </Content>

            <Drawer
                title={
                    <div>
                        <Title level={5} style={{ margin: 0 }}>{selectedProcess?.name}</Title>
                        <Text type="secondary" style={{ fontSize: 12 }}>{selectedProcess?.code}</Text>
                    </div>
                }
                placement="right"
                width={450}
                onClose={() => setSelectedProcess(null)}
                open={!!selectedProcess}
            >
                {selectedProcess && (
                    <div className="space-y-6">
                        <div>
                            <Title level={5} style={{ marginBottom: 16, paddingBottom: 8, borderBottom: '1px solid #f0f0f0' }}>Details</Title>
                            <Descriptions column={1} size="small" labelStyle={{ color: '#8c8c8c', width: 140 }}>
                                <Descriptions.Item label="Owner"><Text strong>{selectedProcess.ownerName || 'Unassigned'}</Text></Descriptions.Item>
                                <Descriptions.Item label="Version"><Tag color="blue">v{selectedProcess.version_no}</Tag></Descriptions.Item>
                                <Descriptions.Item label="Status">
                                    <Badge status={selectedProcess.status === 'EFFECTIVE' ? 'success' : 'processing'} text={selectedProcess.status} />
                                </Descriptions.Item>
                            </Descriptions>

                            <div style={{ marginTop: 24, paddingTop: 16, borderTop: '1px solid #f0f0f0' }}>
                                <Text type="secondary" style={{ fontSize: 12, display: 'block', marginBottom: 8 }}>Description</Text>
                                {selectedProcess.description ? (
                                    <Text>{selectedProcess.description}</Text>
                                ) : (
                                    <Text type="secondary" italic>No description provided.</Text>
                                )}
                            </div>
                        </div>
                    </div>
                )}
            </Drawer>
        </Layout>
    );
}
