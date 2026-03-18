import React, { useEffect, useState } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import {
    Layout,
    Typography,
    Button,
    Tabs,
    Tag,
    Space,
    Card,
    Badge,
    Table,
    Collapse,
    Row,
    Col,
    Select,
    Form,
    Input
} from 'antd';
import {
    FileTextOutlined,
    SaveOutlined,
    SendOutlined,
    PlusOutlined,
    DownOutlined,
    RightOutlined,
    GlobalOutlined,
    ControlOutlined,
    CheckCircleOutlined,
    SafetyCertificateOutlined,
    EyeOutlined,
    LinkOutlined,
    LineChartOutlined,
    AreaChartOutlined,
    AimOutlined,
    SafetyOutlined,
    ThunderboltOutlined,
    CompassOutlined,
    BulbOutlined,
    TeamOutlined,
    BankOutlined,
    ExclamationCircleFilled,
    CheckCircleFilled,
    WarningOutlined,
    TrophyOutlined,
    SafetyCertificateFilled,
    SafetyCertificateTwoTone,
    NodeIndexOutlined,
    BranchesOutlined,
    SwapRightOutlined
} from '@ant-design/icons';
import { roleSheetService } from '../services/rolesheet.service';
import { UIRoleSheet, UIRoleSheetResponsibility, UIRoleSheetProcessRef, UIRoleSheetMeasureRef } from '@/types';
import { useUIStore } from '@/stores/ui.store';

const { Title, Text } = Typography;
const { Panel } = Collapse;

export function RoleSheetEditor() {
    const { id } = useParams<{ id: string }>();
    const navigate = useNavigate();
    const { setPageTitle } = useUIStore();
    const [roleSheet, setRoleSheet] = useState<UIRoleSheet | null>(null);
    const [loading, setLoading] = useState(true);

    useEffect(() => {
        setPageTitle('Role Sheet Editor');
        loadRoleSheet();
    }, [id]);

    const loadRoleSheet = async () => {
        setLoading(true);
        try {
            const data = await roleSheetService.getById(id || 'RS-POS-001');
            setRoleSheet(data);
        } finally {
            setLoading(false);
        }
    };

    if (!roleSheet) return null;

    const groupedResponsibilities = (roleSheet.responsibilities || []).reduce((acc, curr) => {
        const type = curr.responsibility_type;
        if (!acc[type]) acc[type] = [];
        acc[type].push(curr);
        return acc;
    }, {} as Record<string, UIRoleSheetResponsibility[]>);

    const processes = (roleSheet.process_refs as UIRoleSheetProcessRef[]) || [];
    const measures = (roleSheet.measure_refs as UIRoleSheetMeasureRef[]) || [];

    const respColumns = [
        {
            title: 'RESPONSIBILITY',
            dataIndex: 'description',
            key: 'description',
            render: (text: string) => <Text style={{ fontSize: 13, color: '#1E293B' }}>{text}</Text>
        },
        {
            title: 'SOURCE',
            dataIndex: 'responsibility_type',
            key: 'source',
            render: (type: string) => <Text type="secondary" style={{ fontSize: 11 }}>Department Level</Text>
        },
        {
            title: 'OVERRIDE',
            key: 'override',
            render: () => <Text type="secondary">—</Text>
        },
        {
            title: 'EFFECTIVE RESULT',
            dataIndex: 'description',
            key: 'result',
            render: (text: string) => <Text strong style={{ color: '#059669', fontSize: 13 }}>{text}</Text>
        }
    ];

    const tabItems = [
        {
            key: 'purpose',
            label: 'Purpose',
            children: (
                <div style={{ marginTop: 16 }}>
                    <Card bodyStyle={{ padding: '24px' }} style={{ borderRadius: 8 }}>
                        <Title level={5} style={{ marginBottom: 24, fontSize: 14, fontWeight: 600, color: '#1E293B' }}>
                            Purpose Statement
                        </Title>

                        <Form layout="vertical">
                            <Form.Item
                                label={<Text strong style={{ fontSize: 12, color: '#64748B' }}>ROLE PURPOSE *</Text>}
                                required
                            >
                                <Input.TextArea
                                    rows={4}
                                    value={roleSheet.purpose}
                                    style={{ borderRadius: 6, border: '1px solid #E2E8F0', padding: '12px' }}
                                />
                            </Form.Item>

                            <Row gutter={24}>
                                <Col span={12}>
                                    <Form.Item
                                        label={<Text strong style={{ fontSize: 12, color: '#64748B' }}>LINKED POSITION *</Text>}
                                        required
                                    >
                                        <Input
                                            value={roleSheet.positionName}
                                            disabled
                                            style={{ borderRadius: 6, background: '#F8FAFC', border: '1px solid #E2E8F0' }}
                                        />
                                    </Form.Item>
                                </Col>
                                <Col span={12}>
                                    <Form.Item label={<Text strong style={{ fontSize: 12, color: '#64748B' }}>ROLE SHEET LEVEL</Text>}>
                                        <Input
                                            value={roleSheet.level}
                                            disabled
                                            style={{ borderRadius: 6, background: '#F8FAFC', border: '1px solid #E2E8F0' }}
                                        />
                                    </Form.Item>
                                </Col>
                            </Row>
                        </Form>
                    </Card>
                </div>
            )
        },
        {
            key: 'responsibilities', label: 'Responsibilities', children: (
                <div style={{ marginTop: 16 }}>
                    <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 16 }}>
                        <Space size="small">
                            <GlobalOutlined style={{ color: '#3B82F6' }} />
                            <Title level={5} style={{ margin: 0 }}>Responsibilities</Title>
                            <Badge count={roleSheet.responsibilities?.length || 0} style={{ backgroundColor: '#F1F5F9', color: '#64748B', boxShadow: 'none' }} />
                        </Space>
                        <Button type="link" icon={<PlusOutlined />} size="small">Add Row</Button>
                    </div>

                    <Collapse
                        ghost
                        defaultActiveKey={Object.keys(groupedResponsibilities)}
                        expandIcon={({ isActive }) => (isActive ? <DownOutlined style={{ fontSize: 10 }} /> : <RightOutlined style={{ fontSize: 10 }} />)}
                        style={{ background: '#fff' }}
                    >
                        {Object.entries(groupedResponsibilities).map(([group, items]) => (
                            <Panel
                                header={
                                    <Space>
                                        <Text strong style={{ fontSize: 13, textTransform: 'none' }}>{group}</Text>
                                        <Text type="secondary" style={{ fontSize: 11 }}>{items.length}</Text>
                                    </Space>
                                }
                                key={group}
                                style={{ borderBottom: '1px solid #F1F5F9' }}
                            >
                                <Table
                                    dataSource={items}
                                    columns={respColumns}
                                    pagination={false}
                                    size="small"
                                    rowKey="id"
                                    showHeader={true}
                                    bordered={false}
                                    style={{ marginLeft: -16, marginRight: -16 }}
                                />
                            </Panel>
                        ))}
                    </Collapse>
                </div>
            )
        },
        {
            key: 'process_refs', label: 'Process Refs', children: (
                <div style={{ marginTop: 16 }}>
                    {/* Summary Cards */}
                    <Row gutter={16} style={{ marginBottom: 24 }}>
                        <Col span={6}>
                            <Card bodyStyle={{ padding: '16px' }} style={{ borderRadius: 8 }}>
                                <Space size="middle">
                                    <div style={{ background: '#EEF2FF', padding: 8, borderRadius: 8 }}>
                                        <ControlOutlined style={{ fontSize: 20, color: '#4F46E5' }} />
                                    </div>
                                    <div>
                                        <Title level={4} style={{ margin: 0, lineHeight: 1 }}>{processes.length}</Title>
                                        <Text type="secondary" style={{ fontSize: 11 }}>Total Processes</Text>
                                    </div>
                                </Space>
                            </Card>
                        </Col>
                        <Col span={6}>
                            <Card bodyStyle={{ padding: '16px' }} style={{ borderRadius: 8 }}>
                                <Space size="middle">
                                    <div style={{ background: '#ECFDF5', padding: 8, borderRadius: 8 }}>
                                        <CheckCircleOutlined style={{ fontSize: 20, color: '#10B981' }} />
                                    </div>
                                    <div>
                                        <Title level={4} style={{ margin: 0, lineHeight: 1 }}>{processes.filter(p => p.relationship_type === 'Owner').length}</Title>
                                        <Text type="secondary" style={{ fontSize: 11 }}>As Owner</Text>
                                    </div>
                                </Space>
                            </Card>
                        </Col>
                        <Col span={6}>
                            <Card bodyStyle={{ padding: '16px' }} style={{ borderRadius: 8 }}>
                                <Space size="middle">
                                    <div style={{ background: '#F5F3FF', padding: 8, borderRadius: 8 }}>
                                        <SafetyCertificateOutlined style={{ fontSize: 20, color: '#7C3AED' }} />
                                    </div>
                                    <div>
                                        <Title level={4} style={{ margin: 0, lineHeight: 1 }}>{processes.filter(p => p.relationship_type === 'Approver').length}</Title>
                                        <Text type="secondary" style={{ fontSize: 11 }}>As Approver</Text>
                                    </div>
                                </Space>
                            </Card>
                        </Col>
                        <Col span={6}>
                            <Card bodyStyle={{ padding: '16px' }} style={{ borderRadius: 8 }}>
                                <Space size="middle">
                                    <div style={{ background: '#FFF7ED', padding: 8, borderRadius: 8 }}>
                                        <EyeOutlined style={{ fontSize: 20, color: '#EA580C' }} />
                                    </div>
                                    <div>
                                        <Title level={4} style={{ margin: 0, lineHeight: 1 }}>{processes.filter(p => p.relationship_type === 'Reviewer').length}</Title>
                                        <Text type="secondary" style={{ fontSize: 11 }}>As Reviewer</Text>
                                    </div>
                                </Space>
                            </Card>
                        </Col>
                    </Row>

                    {/* Linked Processes Table */}
                    <Card bodyStyle={{ padding: '16px' }} style={{ borderRadius: 8 }}>
                        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 16 }}>
                            <Space size="small">
                                <LinkOutlined style={{ color: '#3B82F6' }} />
                                <Title level={5} style={{ margin: 0 }}>Linked Processes</Title>
                                <Badge count={processes.length} style={{ backgroundColor: '#F1F5F9', color: '#64748B', boxShadow: 'none' }} />
                            </Space>
                            <Space>
                                <Button size="small">All</Button>
                                <Button type="link" icon={<PlusOutlined />} size="small">Link Process</Button>
                            </Space>
                        </div>

                        <Table
                            dataSource={processes}
                            pagination={false}
                            size="small"
                            rowKey="id"
                            columns={[
                                {
                                    title: 'PROCESS CODE',
                                    dataIndex: 'processCode',
                                    key: 'processCode',
                                    render: (text: string) => <Text style={{ color: '#2563EB', fontSize: 12, fontWeight: 500, fontFamily: 'JetBrains Mono' }}>{text}</Text>
                                },
                                {
                                    title: 'PROCESS NAME',
                                    dataIndex: 'processName',
                                    key: 'processName',
                                    render: (text: string) => <Text strong style={{ fontSize: 13 }}>{text}</Text>
                                },
                                {
                                    title: 'CATEGORY',
                                    dataIndex: 'category',
                                    key: 'category',
                                    render: (text: string) => <Text type="secondary" style={{ fontSize: 12 }}>{text}</Text>
                                },
                                {
                                    title: 'CRITICALITY',
                                    dataIndex: 'criticality',
                                    key: 'criticality',
                                    render: (text: string) => {
                                        let color = '#64748B';
                                        if (text === 'Critical') color = '#EF4444';
                                        if (text === 'High') color = '#F59E0B';
                                        return <Text strong style={{ color, fontSize: 11 }}>{text}</Text>
                                    }
                                },
                                {
                                    title: 'ROLE IN PROCESS',
                                    key: 'roleInProcess',
                                    render: (_, record: any) => (
                                        <div>
                                            <Tag color={record.relationship_type === 'Owner' ? 'blue' : record.relationship_type === 'Approver' ? 'green' : 'purple'} style={{ borderRadius: 10, fontSize: 10 }}>{record.roleName}</Tag>
                                            <div style={{ fontSize: 10, color: '#64748B', marginTop: 2 }}>{record.roleDescription}</div>
                                        </div>
                                    )
                                },
                                {
                                    title: 'LINK SOURCE',
                                    key: 'linkSource',
                                    render: (_, record: any) => (
                                        <Space size={4}>
                                            {record.linkSourceType === 'Inherited' && <GlobalOutlined style={{ fontSize: 12, color: '#A855F7' }} />}
                                            <Text type="secondary" style={{ fontSize: 11 }}>{record.linkSource}</Text>
                                        </Space>
                                    )
                                },
                                {
                                    title: 'PFCS',
                                    dataIndex: 'pfcsCount',
                                    key: 'pfcsCount',
                                    align: 'center',
                                    render: (count: number) => <Text strong style={{ color: '#1E293B' }}>{count}</Text>
                                },
                                {
                                    title: 'SOPS',
                                    dataIndex: 'sopsCount',
                                    key: 'sopsCount',
                                    align: 'center',
                                    render: (count: number) => <Text strong style={{ color: '#1E293B' }}>{count}</Text>
                                },
                                {
                                    title: 'MEASURES',
                                    dataIndex: 'measuresCount',
                                    key: 'measuresCount',
                                    align: 'center',
                                    render: (count: number) => <Text strong style={{ color: '#1E293B' }}>{count}</Text>
                                },
                                {
                                    title: 'STATUS',
                                    dataIndex: 'status',
                                    key: 'status',
                                    render: (text: string) => (
                                        <Tag color={text === 'Approved' ? 'success' : 'processing'} style={{ borderRadius: 4, minWidth: 60, textAlign: 'center' }}>
                                            {text}
                                        </Tag>
                                    )
                                }
                            ]}
                        />
                    </Card>
                </div>
            )
        },
        {
            key: 'measure_refs', label: 'Measure Refs', children: (
                <div style={{ marginTop: 16 }}>
                    {/* Summary Cards */}
                    <Row gutter={16} style={{ marginBottom: 24 }}>
                        <Col span={4.8}>
                            <Card bodyStyle={{ padding: '16px' }} style={{ borderRadius: 8 }}>
                                <Space size="middle">
                                    <div style={{ background: '#EEF2FF', padding: 8, borderRadius: 8 }}>
                                        <FileTextOutlined style={{ fontSize: 20, color: '#4F46E5' }} />
                                    </div>
                                    <div>
                                        <Title level={4} style={{ margin: 0, lineHeight: 1 }}>{measures.length}</Title>
                                        <Text type="secondary" style={{ fontSize: 11 }}>Total Measures</Text>
                                    </div>
                                </Space>
                            </Card>
                        </Col>
                        <Col span={4.8}>
                            <Card bodyStyle={{ padding: '16px' }} style={{ borderRadius: 8 }}>
                                <Space size="middle">
                                    <div style={{ background: '#EFF6FF', padding: 8, borderRadius: 8 }}>
                                        <LineChartOutlined style={{ fontSize: 20, color: '#2563EB' }} />
                                    </div>
                                    <div>
                                        <Title level={4} style={{ margin: 0, lineHeight: 1 }}>{measures.filter(m => m.measureType === 'KPI').length}</Title>
                                        <Text type="secondary" style={{ fontSize: 11 }}>KPIs</Text>
                                    </div>
                                </Space>
                            </Card>
                        </Col>
                        <Col span={4.8}>
                            <Card bodyStyle={{ padding: '16px' }} style={{ borderRadius: 8 }}>
                                <Space size="middle">
                                    <div style={{ background: '#ECFDF5', padding: 8, borderRadius: 8 }}>
                                        <ThunderboltOutlined style={{ fontSize: 20, color: '#10B981' }} />
                                    </div>
                                    <div>
                                        <Title level={4} style={{ margin: 0, lineHeight: 1 }}>{measures.filter(m => m.measureType === 'MP').length}</Title>
                                        <Text type="secondary" style={{ fontSize: 11 }}>Process Measures</Text>
                                    </div>
                                </Space>
                            </Card>
                        </Col>
                        <Col span={4.8}>
                            <Card bodyStyle={{ padding: '16px' }} style={{ borderRadius: 8 }}>
                                <Space size="middle">
                                    <div style={{ background: '#FEF2F2', padding: 8, borderRadius: 8 }}>
                                        <AimOutlined style={{ fontSize: 20, color: '#EF4444' }} />
                                    </div>
                                    <div>
                                        <Title level={4} style={{ margin: 0, lineHeight: 1 }}>{measures.filter(m => m.measureType === 'CP').length}</Title>
                                        <Text type="secondary" style={{ fontSize: 11 }}>Control Points</Text>
                                    </div>
                                </Space>
                            </Card>
                        </Col>
                        <Col span={4.8}>
                            <Card bodyStyle={{ padding: '16px' }} style={{ borderRadius: 8 }}>
                                <Space size="middle">
                                    <div style={{ background: '#F5F3FF', padding: 8, borderRadius: 8 }}>
                                        <SafetyOutlined style={{ fontSize: 20, color: '#7C3AED' }} />
                                    </div>
                                    <div>
                                        <Title level={4} style={{ margin: 0, lineHeight: 1 }}>{measures.filter(m => m.roleInMeasure === 'Owner').length}</Title>
                                        <Text type="secondary" style={{ fontSize: 11 }}>Owned by Role</Text>
                                    </div>
                                </Space>
                            </Card>
                        </Col>
                    </Row>

                    {/* Linked Measures Table */}
                    <Card bodyStyle={{ padding: '16px' }} style={{ borderRadius: 8 }}>
                        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 16 }}>
                            <Space size="small">
                                <CompassOutlined style={{ color: '#3B82F6' }} />
                                <Title level={5} style={{ margin: 0 }}>Linked Measures</Title>
                                <Badge count={measures.length} style={{ backgroundColor: '#F1F5F9', color: '#64748B', boxShadow: 'none' }} />
                            </Space>
                            <Space>
                                <Button size="small">All</Button>
                                <Button size="small">KPI / MP / CP</Button>
                                <Button type="link" icon={<PlusOutlined />} size="small">Link Measure</Button>
                            </Space>
                        </div>

                        <Table
                            dataSource={measures}
                            pagination={false}
                            size="small"
                            rowKey="id"
                            columns={[
                                {
                                    title: 'CODE',
                                    dataIndex: 'measureCode',
                                    key: 'measureCode',
                                    render: (text: string) => <Text style={{ color: '#2563EB', fontSize: 12, fontWeight: 500, fontFamily: 'JetBrains Mono' }}>{text}</Text>
                                },
                                {
                                    title: 'MEASURE NAME',
                                    dataIndex: 'measureName',
                                    key: 'measureName',
                                    render: (text: string) => <Text strong style={{ fontSize: 13 }}>{text}</Text>
                                },
                                {
                                    title: 'TYPE',
                                    dataIndex: 'measureType',
                                    key: 'measureType',
                                    render: (text: string) => <Tag color="blue" style={{ borderRadius: 4, fontSize: 10, fontWeight: 600 }}>{text}</Tag>
                                },
                                {
                                    title: 'ROLE',
                                    dataIndex: 'roleInMeasure',
                                    key: 'roleInMeasure',
                                    render: (text: string) => (
                                        <Tag color={text === 'Owner' ? 'blue' : 'orange'} style={{ borderRadius: 4, fontSize: 10, fontWeight: 600, minWidth: 60, textAlign: 'center' }}>
                                            {text}
                                        </Tag>
                                    )
                                },
                                {
                                    title: 'UOM',
                                    dataIndex: 'uom',
                                    key: 'uom',
                                    render: (text: string) => <Text type="secondary" style={{ fontSize: 12 }}>{text}</Text>
                                },
                                {
                                    title: 'TARGET',
                                    dataIndex: 'target',
                                    key: 'target',
                                    render: (text: string) => <Text strong style={{ fontSize: 12 }}>{text}</Text>
                                },
                                {
                                    title: 'FREQUENCY',
                                    dataIndex: 'frequency',
                                    key: 'frequency',
                                    render: (text: string) => <Text type="secondary" style={{ fontSize: 12 }}>{text}</Text>
                                },
                                {
                                    title: 'CRITICALITY',
                                    dataIndex: 'criticality',
                                    key: 'criticality',
                                    render: (text: string) => {
                                        let color = '#64748B';
                                        if (text === 'Critical') color = '#EF4444';
                                        if (text === 'High') color = '#F59E0B';
                                        return <Text strong style={{ color, fontSize: 11 }}>{text}</Text>
                                    }
                                },
                                {
                                    title: 'LINKED VIA',
                                    dataIndex: 'linkedVia',
                                    key: 'linkedVia',
                                    render: (text: string) => (
                                        <Space size={4}>
                                            <LinkOutlined style={{ fontSize: 12, color: '#94A3B8' }} />
                                            <Text type="secondary" style={{ fontSize: 11 }}>{text}</Text>
                                        </Space>
                                    )
                                },
                                {
                                    title: 'STATUS',
                                    dataIndex: 'status',
                                    key: 'status',
                                    render: (text: string) => (
                                        <Tag color={text === 'Effective' ? 'success' : 'default'} style={{ borderRadius: 4, minWidth: 60, textAlign: 'center' }}>
                                            {text}
                                        </Tag>
                                    )
                                }
                            ]}
                        />
                    </Card>
                </div>
            )
        },
        {
            key: 'authority', label: 'Authority', children: (
                <div style={{ marginTop: 16 }}>
                    <Card bodyStyle={{ padding: '16px' }} style={{ borderRadius: 8 }}>
                        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 16 }}>
                            <Space size="small">
                                <SafetyCertificateOutlined style={{ color: '#A855F7' }} />
                                <Title level={5} style={{ margin: 0 }}>Authority Matrix</Title>
                            </Space>
                            <Button type="link" icon={<PlusOutlined />} size="small">Add Authority</Button>
                        </div>

                        <Table
                            dataSource={roleSheet.authority_matrix || []}
                            pagination={false}
                            size="small"
                            rowKey="id"
                            columns={[
                                {
                                    title: 'AUTHORITY',
                                    dataIndex: 'authority',
                                    key: 'authority',
                                    render: (text: string) => <Text strong style={{ fontSize: 13, color: '#1E293B' }}>{text}</Text>
                                },
                                {
                                    title: 'GRANTED',
                                    dataIndex: 'granted',
                                    key: 'granted',
                                    render: (granted: boolean) => (
                                        <Tag color={granted ? 'success' : 'default'} style={{ borderRadius: 4, minWidth: 80, textAlign: 'center', fontWeight: 500 }}>
                                            {granted ? 'Granted' : 'Not Granted'}
                                        </Tag>
                                    )
                                },
                                {
                                    title: 'LEVEL',
                                    dataIndex: 'level',
                                    key: 'level',
                                    render: (text: string) => <Text style={{ fontSize: 12 }}>{text}</Text>
                                },
                                {
                                    title: 'CONSTRAINT / CONDITION',
                                    dataIndex: 'constraint',
                                    key: 'constraint',
                                    render: (text: string) => <Text italic type="secondary" style={{ fontSize: 12 }}>{text}</Text>
                                }
                            ]}
                        />
                    </Card>
                </div>
            )
        },
        {
            key: 'competencies', label: 'Competencies', children: (
                <div style={{ marginTop: 16 }}>
                    {/* Summary Cards */}
                    <Row gutter={16} style={{ marginBottom: 16 }}>
                        <Col span={4.8}>
                            <Card bodyStyle={{ padding: '16px' }} style={{ borderRadius: 8 }}>
                                <Space size="middle">
                                    <div style={{ background: '#EEF2FF', padding: 8, borderRadius: 8 }}>
                                        <BulbOutlined style={{ fontSize: 20, color: '#4F46E5' }} />
                                    </div>
                                    <div>
                                        <Title level={4} style={{ margin: 0, lineHeight: 1 }}>{roleSheet.competencies?.length || 0}</Title>
                                        <Text type="secondary" style={{ fontSize: 11 }}>Total Competencies</Text>
                                    </div>
                                </Space>
                            </Card>
                        </Col>
                        <Col span={4.8}>
                            <Card bodyStyle={{ padding: '16px' }} style={{ borderRadius: 8 }}>
                                <Space size="middle">
                                    <div style={{ background: '#ECFDF5', padding: 8, borderRadius: 8 }}>
                                        <CheckCircleFilled style={{ fontSize: 20, color: '#10B981' }} />
                                    </div>
                                    <div>
                                        <Title level={4} style={{ margin: 0, lineHeight: 1 }}>{roleSheet.competencies?.filter(c => c.status === 'Met').length || 0}</Title>
                                        <Text type="secondary" style={{ fontSize: 11 }}>Fully Met</Text>
                                    </div>
                                </Space>
                            </Card>
                        </Col>
                        <Col span={4.8}>
                            <Card bodyStyle={{ padding: '16px' }} style={{ borderRadius: 8 }}>
                                <Space size="middle">
                                    <div style={{ background: '#FEF2F2', padding: 8, borderRadius: 8 }}>
                                        <WarningOutlined style={{ fontSize: 20, color: '#EF4444' }} />
                                    </div>
                                    <div>
                                        <Title level={4} style={{ margin: 0, lineHeight: 1 }}>{roleSheet.competencies?.filter(c => c.status === 'Gap').length || 0}</Title>
                                        <Text type="secondary" style={{ fontSize: 11 }}>Gaps Identified</Text>
                                    </div>
                                </Space>
                            </Card>
                        </Col>
                        <Col span={4.8}>
                            <Card bodyStyle={{ padding: '16px' }} style={{ borderRadius: 8 }}>
                                <Space size="middle">
                                    <div style={{ background: '#F5F3FF', padding: 8, borderRadius: 8 }}>
                                        <TrophyOutlined style={{ fontSize: 20, color: '#7C3AED' }} />
                                    </div>
                                    <div>
                                        <Title level={4} style={{ margin: 0, lineHeight: 1 }}>1</Title>
                                        <Text type="secondary" style={{ fontSize: 11 }}>Exceeds Required</Text>
                                    </div>
                                </Space>
                            </Card>
                        </Col>
                        <Col span={4.8}>
                            <Card bodyStyle={{ padding: '16px' }} style={{ borderRadius: 8 }}>
                                <Space size="middle">
                                    <div style={{ background: '#EFF6FF', padding: 8, borderRadius: 8 }}>
                                        <SafetyCertificateFilled style={{ fontSize: 20, color: '#2563EB' }} />
                                    </div>
                                    <div>
                                        <Title level={4} style={{ margin: 0, lineHeight: 1 }}>3</Title>
                                        <Text type="secondary" style={{ fontSize: 11 }}>Certs Valid</Text>
                                    </div>
                                </Space>
                            </Card>
                        </Col>
                    </Row>

                    {/* Gap Alert */}
                    {roleSheet.competencies?.some(c => c.status === 'Gap') && (
                        <div style={{
                            background: '#FFFBEB',
                            border: '1px solid #FEF3C7',
                            borderRadius: 8,
                            padding: '12px 16px',
                            marginBottom: 24,
                            display: 'flex',
                            alignItems: 'center',
                            gap: 12
                        }}>
                            <WarningOutlined style={{ color: '#D97706', fontSize: 16 }} />
                            <Text style={{ color: '#92400E', fontSize: 13 }}>
                                <Text strong style={{ color: '#92400E' }}>{roleSheet.competencies.filter(c => c.status === 'Gap').length} competency gaps</Text> detected for the current assignee (Ravi Kumar). Training plans should be initiated to close gaps before the next role review.
                            </Text>
                        </div>
                    )}

                    {/* Competency Matrix Table */}
                    <Card bodyStyle={{ padding: '16px' }} style={{ borderRadius: 8 }}>
                        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 16 }}>
                            <Space size="small">
                                <SafetyOutlined style={{ color: '#3B82F6' }} />
                                <Title level={5} style={{ margin: 0 }}>Competency Matrix</Title>
                                <Badge count={roleSheet.competencies?.length || 0} style={{ backgroundColor: '#F1F5F9', color: '#64748B', boxShadow: 'none' }} />
                            </Space>
                            <Space>
                                <Select size="small" defaultValue="all" style={{ width: 120 }}>
                                    <Select.Option value="all">All</Select.Option>
                                    <Select.Option value="gap">Gaps Only</Select.Option>
                                </Select>
                                <Button type="link" icon={<PlusOutlined />} size="small">Add Competency</Button>
                            </Space>
                        </div>

                        <Table
                            dataSource={roleSheet.competencies || []}
                            pagination={false}
                            size="small"
                            rowKey="id"
                            columns={[
                                {
                                    title: 'COMPETENCY',
                                    dataIndex: 'name',
                                    key: 'name',
                                    render: (text: string) => <Text style={{ fontSize: 13, color: '#1E293B' }}>{text}</Text>
                                },
                                {
                                    title: 'REQUIRED LEVEL',
                                    dataIndex: 'requiredLevel',
                                    key: 'requiredLevel',
                                    align: 'center',
                                    render: (level: string) => (
                                        <Space direction="vertical" size={2} align="center">
                                            <Space size={2}>
                                                <div style={{ width: 6, height: 6, borderRadius: '50%', background: '#10B981' }} />
                                                {(level === 'Practitioner' || level === 'Expert') && <div style={{ width: 6, height: 6, borderRadius: '50%', background: '#10B981' }} />}
                                                {level === 'Expert' && <div style={{ width: 6, height: 6, borderRadius: '50%', background: '#10B981' }} />}
                                            </Space>
                                            <Text type="secondary" style={{ fontSize: 10 }}>{level}</Text>
                                        </Space>
                                    )
                                },
                                {
                                    title: 'CURRENT LEVEL',
                                    dataIndex: 'currentLevel',
                                    key: 'currentLevel',
                                    align: 'center',
                                    render: (level: string, record) => (
                                        <Space direction="vertical" size={2} align="center">
                                            <Space size={2}>
                                                <div style={{ width: 6, height: 6, borderRadius: '50%', background: record.status === 'Gap' ? '#94A3B8' : '#10B981' }} />
                                                {(level === 'Practitioner' || level === 'Expert') && <div style={{ width: 6, height: 6, borderRadius: '50%', background: (record.status === 'Gap' && (level as any) === 'Practitioner') ? '#10B981' : (record.status === 'Gap' && (level as any) === 'Awareness') ? '#94A3B8' : '#10B981' }} />}
                                                {level === 'Expert' && <div style={{ width: 6, height: 6, borderRadius: '50%', background: '#10B981' }} />}
                                                {(record.requiredLevel === 'Expert' && level !== 'Expert') && <div style={{ width: 6, height: 6, borderRadius: '50%', background: '#CBD5E1' }} />}
                                                {(record.requiredLevel === 'Practitioner' && level === 'Awareness') && <div style={{ width: 6, height: 6, borderRadius: '50%', background: '#CBD5E1' }} />}
                                            </Space>
                                            <Text type="secondary" style={{ fontSize: 10 }}>{level || 'Not Evaluated'}</Text>
                                        </Space>
                                    )
                                },
                                {
                                    title: 'STATUS',
                                    dataIndex: 'status',
                                    key: 'status',
                                    render: (status: string) => (
                                        <Tag
                                            icon={status === 'Met' ? <CheckCircleFilled /> : <ExclamationCircleFilled />}
                                            color={status === 'Met' ? 'success' : 'error'}
                                            style={{ borderRadius: 12, padding: '0 8px', fontSize: 11 }}
                                        >
                                            {status}
                                        </Tag>
                                    )
                                },
                                {
                                    title: 'SOURCE',
                                    dataIndex: 'source',
                                    key: 'source',
                                    render: (text: string) => (
                                        <Space size={4}>
                                            {text.includes('Dept') ? <ControlOutlined style={{ fontSize: 12, color: '#A855F7' }} /> : text.includes('Site') ? <GlobalOutlined style={{ fontSize: 12, color: '#A855F7' }} /> : <SafetyCertificateOutlined style={{ fontSize: 12, color: '#64748B' }} />}
                                            <Text type="secondary" style={{ fontSize: 11 }}>{text}</Text>
                                        </Space>
                                    )
                                },
                                {
                                    title: 'NOTES',
                                    dataIndex: 'notes',
                                    key: 'notes',
                                    render: (text: string) => <Text type="secondary" style={{ fontSize: 11 }}>{text}</Text>
                                }
                            ]}
                        />
                    </Card>
                </div>
            )
        },
        {
            key: 'inheritance', label: 'Inheritance', children: (
                <div style={{ marginTop: 16 }}>
                    {/* Inherited Levels */}
                    {roleSheet.inheritance?.levels.map(level => (
                        <Card
                            key={level.id}
                            bodyStyle={{ padding: '12px 16px' }}
                            style={{ borderRadius: 8, marginBottom: 12, borderLeft: level.type === 'base' ? '4px solid #A855F7' : '4px solid #A855F7' }}
                        >
                            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 8 }}>
                                <Space size="small">
                                    <NodeIndexOutlined style={{ color: '#A855F7' }} />
                                    <Title level={5} style={{ margin: 0, fontSize: 13 }}>
                                        Inherited From: <Text strong style={{ color: '#6D28D9' }}>{level.source}</Text>
                                        <Badge count={`${level.itemCount} items`} style={{ backgroundColor: '#F1F5F9', color: '#64748B', marginLeft: 8, boxShadow: 'none' }} />
                                    </Title>
                                </Space>
                                <Tag color="success" style={{ borderRadius: 4, margin: 0 }}>
                                    {level.type}
                                </Tag>
                            </div>
                            <div style={{ background: '#F0F9FF', border: '1px solid #BAE6FD', borderRadius: 4, padding: '8px 12px' }}>
                                <Text type="secondary" style={{ fontSize: 12, color: '#0369A1' }}>
                                    Items inherited from this level. Overrides appear at the Position level only.
                                </Text>
                            </div>
                        </Card>
                    ))}

                    {/* Overrides Section */}
                    <Card bodyStyle={{ padding: '16px' }} style={{ borderRadius: 8, marginTop: 24 }}>
                        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 20 }}>
                            <Space size="small">
                                <BranchesOutlined style={{ color: '#3B82F6' }} />
                                <Title level={5} style={{ margin: 0 }}>Overridden At Position Level</Title>
                            </Space>
                            <Badge count={`${roleSheet.inheritance?.overrides.length || 0} overrides`} style={{ backgroundColor: '#F1F5F9', color: '#64748B', boxShadow: 'none' }} />
                        </div>

                        <div style={{ display: 'flex', flexDirection: 'column', gap: 16 }}>
                            {roleSheet.inheritance?.overrides.map(override => (
                                <div key={override.id} style={{ paddingBottom: 16, borderBottom: '1px solid #F1F5F9' }}>
                                    <Text strong style={{ display: 'block', marginBottom: 4, color: '#1E293B' }}>{override.description}</Text>
                                    <Space size="small" style={{ fontSize: 11 }}>
                                        <Text type="secondary">Inherited: {override.inheritedValue}</Text>
                                        <SwapRightOutlined style={{ color: '#94A3B8' }} />
                                        <Text strong style={{ color: '#F59E0B' }}>Override: {override.overrideValue}</Text>
                                    </Space>
                                </div>
                            ))}
                        </div>
                    </Card>
                </div>
            )
        },
        { key: 'history', label: 'History' },
    ];

    return (
        <div style={{ background: '#F8FAFC', minHeight: '100%', paddingBottom: 40 }}>
            <Card bordered={false} style={{ borderRadius: 0, marginBottom: 2, background: '#fff' }} bodyStyle={{ padding: '12px 24px' }}>
                <Row align="middle" justify="space-between">
                    <Col>
                        <Space align="start" size="middle">
                            <div style={{ background: '#F1F5F9', padding: 8, borderRadius: 6 }}>
                                <FileTextOutlined style={{ fontSize: 20, color: '#475569' }} />
                            </div>
                            <div>
                                <Space size="small">
                                    <Title level={4} style={{ margin: 0, fontSize: 18 }}>{roleSheet.positionName} Role Sheet</Title>
                                    <Tag color="blue" style={{ borderRadius: 4, fontWeight: 500 }}>{roleSheet.status}</Tag>
                                    <Text type="secondary" style={{ fontSize: 12 }}>v{roleSheet.version_no}.0 - {roleSheet.level}</Text>
                                </Space>
                                <div style={{ marginTop: 4 }}>
                                    <Text type="secondary" style={{ fontSize: 11 }}>
                                        {roleSheet.id} · {roleSheet.responsibilities?.length} responsibilities · Position: {roleSheet.positionName}
                                    </Text>
                                </div>
                            </div>
                        </Space>
                    </Col>
                    <Col>
                        <Space>
                            <Button icon={<SaveOutlined />} size="middle">Save Draft</Button>
                            <Button type="primary" icon={<SendOutlined />} size="middle" style={{ background: '#2563EB' }}>
                                Submit for Approval
                            </Button>
                        </Space>
                    </Col>
                </Row>
            </Card>

            <div style={{ background: '#fff', padding: '0 24px' }}>
                <Tabs
                    defaultActiveKey="responsibilities"
                    items={tabItems}
                    style={{ marginBottom: 0 }}
                    tabBarStyle={{ marginBottom: 0, borderBottom: '1px solid #F1F5F9' }}
                />
            </div>
        </div>
    );
}
