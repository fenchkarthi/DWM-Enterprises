import React, { useEffect } from 'react';
import { List, Typography, Badge, Button, Space, Skeleton, Card } from 'antd';
import { BellOutlined, CheckOutlined } from '@ant-design/icons';
import { useNotifications } from '../hooks/useGovernance';
import { governanceService } from '../services/governance.service';
import { useUIStore } from '@/stores/ui.store';
import { useQueryClient } from '@tanstack/react-query';
import { governanceKeys } from '../hooks/useGovernance';

const { Title, Text } = Typography;

export function NotificationsPage() {
    const { setPageTitle } = useUIStore();
    const { data: notifications, isLoading } = useNotifications();
    const queryClient = useQueryClient();

    useEffect(() => {
        setPageTitle('Notifications');
    }, [setPageTitle]);

    const handleMarkAsRead = async (id: string, e: React.MouseEvent) => {
        e.stopPropagation();
        await governanceService.markNotificationRead(id);
        queryClient.invalidateQueries({ queryKey: governanceKeys.allNotifications });
    };

    return (
        <div style={{ maxWidth: 800, margin: '0 auto' }}>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 24 }}>
                <Title level={4} style={{ margin: 0, display: 'flex', alignItems: 'center', gap: 8 }}>
                    <BellOutlined /> Inbox
                </Title>
                <Button type="link">Mark all as read</Button>
            </div>

            <Card bodyStyle={{ padding: 0 }} bordered={false} style={{ boxShadow: '0 1px 2px 0 rgba(0, 0, 0, 0.05)' }}>
                <List
                    loading={isLoading}
                    itemLayout="horizontal"
                    dataSource={notifications || []}
                    renderItem={(item) => (
                        <List.Item
                            actions={item.read_at ? [] : [
                                <Button
                                    type="text"
                                    icon={<CheckOutlined />}
                                    onClick={(e) => handleMarkAsRead(item.id, e)}
                                    size="small"
                                />
                            ]}
                            style={{
                                padding: 16,
                                backgroundColor: item.read_at ? '#fafafa' : '#fff',
                                cursor: 'pointer',
                                transition: 'background-color 0.2s',
                                borderBottom: '1px solid #f0f0f0'
                            }}
                            className="hover:bg-gray-50"
                        >
                            <Skeleton avatar title={false} loading={isLoading} active>
                                <List.Item.Meta
                                    avatar={
                                        <Badge dot={!item.read_at} color="blue" offset={[-4, 4]}>
                                            <div style={{ width: 40, height: 40, borderRadius: '50%', background: item.read_at ? '#f0f0f0' : '#e6f4ff', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
                                                <BellOutlined style={{ color: item.read_at ? '#bfbfbf' : '#1677ff' }} />
                                            </div>
                                        </Badge>
                                    }
                                    title={
                                        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                                            <span style={{ fontWeight: item.read_at ? 'normal' : 600 }}>{item.title}</span>
                                            <Text type="secondary" style={{ fontSize: 12 }}>{new Date(item.created_at).toLocaleDateString()}</Text>
                                        </div>
                                    }
                                    description={<Text type="secondary">{item.body}</Text>}
                                />
                            </Skeleton>
                        </List.Item>
                    )}
                />
            </Card>
        </div>
    );
}
