import React, { useEffect, useState, useMemo } from 'react';
import { Tree, Card, Typography, Spin, Descriptions, Empty, Tag, Layout, Space } from 'antd';
import { useOrganizationTree } from '../hooks/useOrganization';
import { UIOrgUnit } from '@/types';
import { ApartmentOutlined } from '@ant-design/icons';
import { useUIStore } from '@/stores/ui.store';

const { Title, Text } = Typography;
const { Sider, Content } = Layout;

export function OrganizationPage() {
    const { setPageTitle } = useUIStore();
    const { data: treeData, isLoading } = useOrganizationTree();
    const [selectedKeys, setSelectedKeys] = useState<React.Key[]>([]);
    const [selectedNode, setSelectedNode] = useState<UIOrgUnit | null>(null);

    useEffect(() => {
        setPageTitle('Organization Structure');
    }, [setPageTitle]);

    // Ant Design tree expects title/key/children structure
    const formatTreeData = (nodes: UIOrgUnit[]): any[] => {
        return nodes.map(({ children, ...node }) => ({
            ...node,
            title: node.name,
            key: node.org_unit_id || node.id,
            icon: <ApartmentOutlined />,
            children: children ? formatTreeData(children) : [],
        }));
    };

    const treeNodes = useMemo(() => treeData ? formatTreeData(treeData) : [], [treeData]);

    const handleSelect = (keys: React.Key[], info: any) => {
        setSelectedKeys(keys);
        if (info.selectedNodes.length > 0) {
            setSelectedNode(info.selectedNodes[0]);
        } else {
            setSelectedNode(null);
        }
    };

    return (
        <Layout style={{ background: 'transparent', height: '100%', gap: 24, flexDirection: 'row' }}>
            <Sider width={350} style={{ background: '#fff', borderRadius: 8, overflow: 'hidden', border: '1px solid #f0f0f0', display: 'flex', flexDirection: 'column' }}>
                <div style={{ padding: '16px 24px', borderBottom: '1px solid #f0f0f0', background: '#fafafa' }}>
                    <Title level={5} style={{ margin: 0 }}>Hierarchy</Title>
                </div>
                <div style={{ flex: 1, padding: 16, overflow: 'auto' }}>
                    {isLoading ? <Spin /> : (
                        <Tree
                            showIcon
                            defaultExpandAll
                            selectedKeys={selectedKeys}
                            onSelect={handleSelect}
                            treeData={treeNodes}
                        />
                    )}
                </div>
            </Sider>

            <Content style={{ background: '#fff', borderRadius: 8, padding: 24, border: '1px solid #f0f0f0', overflow: 'auto' }}>
                {selectedNode ? (
                    <div style={{ maxWidth: 800 }}>
                        <div style={{ display: 'flex', alignItems: 'flex-start', justifyContent: 'space-between', marginBottom: 24 }}>
                            <div>
                                <Title level={2} style={{ margin: 0, marginBottom: 8 }}>{selectedNode.name}</Title>
                                <Space size="middle">
                                    <Text keyboard>{selectedNode.code}</Text>
                                    <Tag color="blue">{selectedNode.type}</Tag>
                                    <Tag color={selectedNode.active_flag ? 'green' : 'red'}>
                                        {selectedNode.active_flag ? 'ACTIVE' : 'INACTIVE'}
                                    </Tag>
                                </Space>
                            </div>
                        </div>

                        <Card style={{ marginBottom: 24 }} bordered={false} className="bg-slate-50 border border-slate-200">
                            <Descriptions column={2} size="small">
                                <Descriptions.Item label="Level">L{selectedNode.level}</Descriptions.Item>
                                <Descriptions.Item label="Type">{selectedNode.type}</Descriptions.Item>
                                <Descriptions.Item label="Created At">
                                    {selectedNode.created_at ? new Date(selectedNode.created_at).toLocaleDateString() : 'N/A'}
                                </Descriptions.Item>
                                <Descriptions.Item label="Version">v{selectedNode.version_no}</Descriptions.Item>
                            </Descriptions>
                        </Card>

                        <Title level={4}>Sub-Units ({selectedNode.children?.length || 0})</Title>
                        {selectedNode.children && selectedNode.children.length > 0 ? (
                            <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 16, marginTop: 16 }}>
                                {selectedNode.children.map((child: any) => (
                                    <Card key={child.org_unit_id} size="small" hoverable>
                                        <div style={{ display: 'flex', justifyContent: 'space-between' }}>
                                            <Text strong>{child.name}</Text>
                                            <Text type="secondary" style={{ fontSize: 12 }}>{child.type}</Text>
                                        </div>
                                    </Card>
                                ))}
                            </div>
                        ) : (
                            <Text type="secondary">No sub-units found under this organization node.</Text>
                        )}
                    </div>
                ) : (
                    <div style={{ height: '100%', display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center' }}>
                        <Empty
                            description="Select an organization unit from the hierarchy"
                            image={Empty.PRESENTED_IMAGE_SIMPLE}
                        />
                    </div>
                )}
            </Content>
        </Layout>
    );
}

