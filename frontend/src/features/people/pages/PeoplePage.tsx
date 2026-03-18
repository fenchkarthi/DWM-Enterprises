import React, { useEffect, useState } from 'react';
import { Table, Tag, Typography, Drawer, Descriptions, Badge, Layout, Avatar, Space } from 'antd';
import { UserOutlined } from '@ant-design/icons';
import { usePeople } from '../hooks/usePeople';
import { UIPerson } from '@/types';
import { useUIStore } from '@/stores/ui.store';

const { Title, Text } = Typography;
const { Content } = Layout;

export function PeoplePage() {
    const { setPageTitle } = useUIStore();
    const { data: people, isLoading } = usePeople();
    const [selectedPerson, setSelectedPerson] = useState<UIPerson | null>(null);

    useEffect(() => {
        setPageTitle('People Directory');
    }, [setPageTitle]);

    const columns = [
        {
            title: 'Person',
            key: 'person',
            render: (record: UIPerson) => (
                <Space>
                    <Avatar style={{ backgroundColor: '#1677ff' }} icon={<UserOutlined />} />
                    <div>
                        <div style={{ fontWeight: 500 }}>{record.full_name}</div>
                        <div style={{ fontSize: 12, color: '#8c8c8c' }}>{record.employee_code || record.employee_id}</div>
                    </div>
                </Space>
            ),
        },
        {
            title: 'Type',
            dataIndex: 'employment_type',
            key: 'employment_type',
            render: (type: string) => <Text type="secondary" style={{ textTransform: 'capitalize' }}>{type?.toLowerCase() || 'Standard'}</Text>,
        },
        {
            title: 'Home Dept',
            dataIndex: 'homeOrgUnitName',
            key: 'homeOrgUnitName',
        },
        {
            title: 'Status',
            dataIndex: 'status',
            key: 'status',
            render: (status: string) => {
                const isActive = status === 'ACTIVE' || status === undefined; // Mock data might not have status mapped perfectly
                return <Badge status={isActive ? 'success' : 'error'} text={isActive ? 'ACTIVE' : 'INACTIVE'} />;
            },
        },
    ];

    return (
        <Layout style={{ background: 'transparent', height: '100%' }}>
            <Content style={{ background: '#fff', borderRadius: 8, padding: 16 }}>
                <Table
                    columns={columns}
                    dataSource={people || []}
                    rowKey="id"
                    loading={isLoading}
                    pagination={{ pageSize: 15 }}
                    onRow={(record) => ({
                        onClick: () => setSelectedPerson(record),
                        style: { cursor: 'pointer' }
                    })}
                />
            </Content>

            <Drawer
                title={
                    <Space>
                        <Avatar style={{ backgroundColor: '#1677ff' }} icon={<UserOutlined />} />
                        <div>
                            <Title level={5} style={{ margin: 0 }}>{selectedPerson?.full_name}</Title>
                            <Text type="secondary" style={{ fontSize: 12 }}>{selectedPerson?.email}</Text>
                        </div>
                    </Space>
                }
                placement="right"
                width={450}
                onClose={() => setSelectedPerson(null)}
                open={!!selectedPerson}
            >
                {selectedPerson && (
                    <div className="space-y-6">
                        <div>
                            <Title level={5} style={{ marginBottom: 16, paddingBottom: 8, borderBottom: '1px solid #f0f0f0' }}>Contact & Identity</Title>
                            <Descriptions column={1} size="small" labelStyle={{ color: '#8c8c8c', width: 140 }}>
                                <Descriptions.Item label="Emp Code"><Text strong>{selectedPerson.employee_code || selectedPerson.employee_id}</Text></Descriptions.Item>
                                <Descriptions.Item label="Email">{selectedPerson.email}</Descriptions.Item>
                                <Descriptions.Item label="Type"><Text style={{ textTransform: 'capitalize' }}>{selectedPerson.employment_type?.toLowerCase() || 'Standard'}</Text></Descriptions.Item>
                            </Descriptions>
                        </div>

                        <div>
                            <Title level={5} style={{ marginBottom: 16, paddingBottom: 8, borderBottom: '1px solid #f0f0f0' }}>Organization</Title>
                            <Descriptions column={1} size="small" labelStyle={{ color: '#8c8c8c', width: 140 }}>
                                <Descriptions.Item label="Home Dept"><Text strong>{selectedPerson.homeOrgUnitName || 'N/A'}</Text></Descriptions.Item>
                                <Descriptions.Item label="Status">
                                    <Badge status={(selectedPerson.status === 'ACTIVE' || !selectedPerson.status) ? 'success' : 'error'} text={(selectedPerson.status === 'ACTIVE' || !selectedPerson.status) ? 'ACTIVE' : 'INACTIVE'} />
                                </Descriptions.Item>
                            </Descriptions>
                        </div>
                    </div>
                )}
            </Drawer>
        </Layout>
    );
}
