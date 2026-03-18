import React, { useEffect, useState } from 'react';
import { Table, Tag, Typography, Drawer, Descriptions, Badge, Layout } from 'antd';
import { usePositions } from '../hooks/usePositions';
import { UIPosition } from '@/types';
import { useUIStore } from '@/stores/ui.store';

const { Title, Text } = Typography;
const { Content } = Layout;

export function PositionsPage() {
    const { setPageTitle } = useUIStore();
    const { data: positions, isLoading } = usePositions();
    const [selectedPos, setSelectedPos] = useState<UIPosition | null>(null);

    useEffect(() => {
        setPageTitle('Positions');
    }, [setPageTitle]);

    const columns = [
        {
            title: 'Code',
            dataIndex: 'code',
            key: 'code',
            render: (text: string) => <Text type="secondary" code>{text}</Text>,
        },
        {
            title: 'Position Title',
            dataIndex: 'title',
            key: 'title',
            render: (text: string) => <Text strong>{text}</Text>,
        },
        {
            title: 'Organization Unit',
            dataIndex: 'orgUnitName',
            key: 'orgUnitName',
        },
        {
            title: 'Level',
            dataIndex: 'level',
            key: 'level',
            render: (level: string) => <Tag color="blue">{level}</Tag>,
        },
        {
            title: 'Status',
            dataIndex: 'active_flag',
            key: 'active_flag',
            render: (active: boolean) => (
                <Badge status={active ? 'success' : 'error'} text={active ? 'ACTIVE' : 'INACTIVE'} />
            ),
        },
    ];

    return (
        <Layout style={{ background: 'transparent', height: '100%' }}>
            <Content style={{ background: '#fff', borderRadius: 8, padding: 16 }}>
                <Table
                    columns={columns}
                    dataSource={positions || []}
                    rowKey="position_id"
                    loading={isLoading}
                    pagination={{ pageSize: 15 }}
                    onRow={(record) => ({
                        onClick: () => setSelectedPos(record),
                        style: { cursor: 'pointer' }
                    })}
                />
            </Content>

            <Drawer
                title={
                    <div>
                        <Title level={5} style={{ margin: 0 }}>{selectedPos?.title}</Title>
                        <Text type="secondary" style={{ fontSize: 12 }}>{selectedPos?.code}</Text>
                    </div>
                }
                placement="right"
                width={450}
                onClose={() => setSelectedPos(null)}
                open={!!selectedPos}
            >
                {selectedPos && (
                    <div className="space-y-6">
                        <div>
                            <Title level={5} style={{ marginBottom: 16, paddingBottom: 8, borderBottom: '1px solid #f0f0f0' }}>General Details</Title>
                            <Descriptions column={1} size="small" labelStyle={{ color: '#8c8c8c', width: 140 }}>
                                <Descriptions.Item label="Org Unit"><Text strong>{selectedPos.orgUnitName || 'N/A'}</Text></Descriptions.Item>
                                <Descriptions.Item label="Level"><Tag color="blue">{selectedPos.level}</Tag></Descriptions.Item>
                                <Descriptions.Item label="Reports To">{selectedPos.reportsToName || 'None'}</Descriptions.Item>
                                <Descriptions.Item label="Status">
                                    <Badge status={selectedPos.active_flag ? 'success' : 'error'} text={selectedPos.active_flag ? 'ACTIVE' : 'INACTIVE'} />
                                </Descriptions.Item>
                            </Descriptions>
                        </div>

                        <div>
                            <Title level={5} style={{ marginBottom: 16, paddingBottom: 8, borderBottom: '1px solid #f0f0f0' }}>Permissions & Scope</Title>
                            <Descriptions column={1} size="small" labelStyle={{ color: '#8c8c8c', width: 140 }}>
                                <Descriptions.Item label="Can Own Process">
                                    <Badge status={selectedPos.can_own_process ? 'success' : 'default'} text={selectedPos.can_own_process ? 'Yes' : 'No'} />
                                </Descriptions.Item>
                                <Descriptions.Item label="Can Approve">
                                    <Badge status={selectedPos.can_approve ? 'success' : 'default'} text={selectedPos.can_approve ? 'Yes' : 'No'} />
                                </Descriptions.Item>
                                <Descriptions.Item label="Can Audit">
                                    <Badge status={selectedPos.can_audit ? 'success' : 'default'} text={selectedPos.can_audit ? 'Yes' : 'No'} />
                                </Descriptions.Item>
                            </Descriptions>
                        </div>
                    </div>
                )}
            </Drawer>
        </Layout>
    );
}
