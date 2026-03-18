import React, { useState, useEffect } from 'react';
import { Table, Button, Space, Tag, Typography, Layout, theme, Empty, Spin } from 'antd';
import { useApprovals, useApprovalDecision } from '../hooks/useGovernance';
import { UIApprovalRequest } from '@/types';
import { UserOutlined, CheckOutlined, CloseOutlined, EditOutlined } from '@ant-design/icons';
import { useUIStore } from '@/stores/ui.store';

const { Title, Text } = Typography;
const { Sider, Content } = Layout;

export function ApprovalInbox() {
    const { setPageTitle } = useUIStore();
    const [selectedId, setSelectedId] = useState<string | null>(null);

    const { data: approvals, isLoading, isError } = useApprovals();
    const { mutate: makeDecision, isPending: isDecisionPending } = useApprovalDecision();

    useEffect(() => {
        setPageTitle('Approval Inbox');
    }, [setPageTitle]);

    const handleDecision = (decision: 'APPROVED' | 'REJECTED' | 'REQUESTS_CHANGES') => {
        if (!selectedId) return;
        makeDecision({ id: selectedId, decision, comments: `User ${decision.toLowerCase()} via UI.` });
        setSelectedId(null);
    };

    const selectedReq = approvals?.find(a => a.id === selectedId);

    const columns = [
        {
            title: 'Request ID',
            dataIndex: 'request_id',
            key: 'request_id',
            render: (text: string) => <Text type="secondary" style={{ fontFamily: 'monospace' }}>{text}</Text>,
        },
        {
            title: 'Type',
            dataIndex: 'object_type',
            key: 'object_type',
            render: (type: string) => <Tag color="geekblue">{type}</Tag>,
        },
        {
            title: 'Requester',
            dataIndex: 'requesterName',
            key: 'requesterName',
            render: (name: string) => (
                <Space>
                    <UserOutlined style={{ color: '#1677ff' }} />
                    <Text strong>{name}</Text>
                </Space>
            ),
        },
        {
            title: 'Date',
            dataIndex: 'requested_at',
            key: 'requested_at',
            render: (dateStr: string) => <Text type="secondary">{new Date(dateStr).toLocaleDateString()}</Text>,
        },
        {
            title: 'Status',
            dataIndex: 'status',
            key: 'status',
            render: (status: string) => {
                const color = status === 'PENDING' ? 'orange' : status === 'APPROVED' ? 'green' : 'red';
                return <Tag color={color}>{status}</Tag>;
            },
        },
    ];

    if (isError) return <Empty description="Failed to load approvals" />;

    return (
        <Layout style={{ background: 'transparent', height: '100%', flexDirection: 'row', gap: 24 }}>
            <Content style={{ minWidth: 0, background: '#fff', borderRadius: 8, padding: 16 }}>
                <Table
                    columns={columns}
                    dataSource={approvals}
                    rowKey="id"
                    loading={isLoading}
                    pagination={{ pageSize: 10 }}
                    rowSelection={{
                        type: 'radio',
                        selectedRowKeys: selectedId ? [selectedId] : [],
                        onChange: (keys) => setSelectedId(keys[0] as string)
                    }}
                    onRow={(record) => ({
                        onClick: () => {
                            setSelectedId(record.id);
                        }
                    })}
                    style={{ cursor: 'pointer' }}
                />
            </Content>

            {selectedReq && (
                <Sider
                    width={400}
                    style={{ background: '#fff', borderRadius: 8, overflow: 'hidden', display: 'flex', flexDirection: 'column', border: '1px solid #f0f0f0' }}
                >
                    <div className="p-4 border-b border-gray-100">
                        <Title level={5} style={{ margin: 0 }}>Review Request</Title>
                        <Text type="secondary">{selectedReq.id}</Text>
                    </div>

                    <div className="flex-1 p-6 space-y-4" style={{ backgroundColor: '#fafafa' }}>
                        <div className="bg-white p-4 rounded-md border border-gray-200">
                            <Space direction="vertical" style={{ width: '100%' }}>
                                <div className="flex justify-between border-b pb-2">
                                    <Text type="secondary">Object Type</Text>
                                    <Tag color="geekblue">{selectedReq.object_type}</Tag>
                                </div>
                                <div className="flex justify-between border-b pb-2">
                                    <Text type="secondary">Object ID</Text>
                                    <Text strong code>{selectedReq.object_id}</Text>
                                </div>
                                <div className="flex justify-between">
                                    <Text type="secondary">Requester</Text>
                                    <Text strong>{selectedReq.requesterName}</Text>
                                </div>
                            </Space>
                        </div>
                    </div>

                    <div className="p-4 border-t border-gray-200 bg-white flex justify-end gap-2">
                        <Button
                            loading={isDecisionPending}
                            onClick={() => handleDecision('REQUESTS_CHANGES')}
                            icon={<EditOutlined />}
                        >
                            Request Changes
                        </Button>
                        <Button
                            danger
                            loading={isDecisionPending}
                            onClick={() => handleDecision('REJECTED')}
                            icon={<CloseOutlined />}
                        >
                            Reject
                        </Button>
                        <Button
                            type="primary"
                            style={{ background: '#52c41a' }}
                            loading={isDecisionPending}
                            onClick={() => handleDecision('APPROVED')}
                            icon={<CheckOutlined />}
                        >
                            Approve
                        </Button>
                    </div>
                </Sider>
            )}
        </Layout>
    );
}
