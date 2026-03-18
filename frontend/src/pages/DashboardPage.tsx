import React, { useEffect } from 'react';
import { useUIStore } from '@/stores/ui.store';
import { Card, Statistic, Table, Tag, Typography, Space, Avatar, Badge, Row, Col, Timeline } from 'antd';
import {
    FileTextOutlined,
    CheckSquareOutlined,
    WarningOutlined,
    ClockCircleOutlined,
    CalendarOutlined,
    ArrowRightOutlined,
} from '@ant-design/icons';

const { Text, Title, Link } = Typography;

/* ── Mock Data (matching UX spec exactly) ── */

const approvalData = [
    { key: '1', id: 'APR-2026-001', type: 'SOP', title: 'Assembly Line Setup Rev 2.1', submittedBy: 'Priya Nair', step: 'Reviewer', due: '03-15', status: 'Under Review' },
    { key: '2', id: 'APR-2026-002', type: 'ROLE SHEET', title: 'Production Supervisor Role Sheet v3', submittedBy: 'Anand Raj', step: 'Approver', due: '03-16', status: 'Submitted' },
    { key: '3', id: 'APR-2026-003', type: 'PFC', title: 'Engine Assembly Process Flow', submittedBy: 'Deepa Krishnan', step: 'Approver', due: '03-14', status: 'Under Review' },
    { key: '4', id: 'APR-2026-004', type: 'MEASURE', title: 'First Pass Yield KPI', submittedBy: 'Suresh Babu', step: 'Reviewer', due: '03-18', status: 'Submitted' },
    { key: '5', id: 'APR-2026-005', type: 'SOP', title: 'Quality Checkpoint SOP v1.3', submittedBy: 'Meena Sundaram', step: 'Reviewer', due: '03-19', status: 'Submitted' },
    { key: '6', id: 'APR-2026-006', type: 'PROCESS', title: 'Incoming Goods Receiving Process', submittedBy: 'Ramesh Pillai', step: 'Approver', due: '03-20', status: 'Submitted' },
];

const gapData = [
    { key: '1', position: 'Quality Inspector', context: 'Chennai / QC Department · Line 1 / Day Shift', issue: 'No active assignment', count: 3 },
    { key: '2', position: 'Shift Supervisor', context: 'Chennai / Assembly · Line 2 / Day Shift', issue: 'No active assignment', count: 2 },
    { key: '3', position: 'Safety Officer', context: 'Chennai Site · All Departments', issue: 'Position vacant', count: 4 },
    { key: '4', position: 'Maintenance Lead', context: 'Chennai / Maintenance · All Lines', issue: 'Assignment expired', count: 1 },
    { key: '5', position: 'Logistics Lead', context: 'Chennai / Logistics · All Lines', issue: 'Position inactive', count: 2 },
];

const activityData = [
    { key: '1', action: 'SOP Approved', detail: 'Welding Process SOP v1.2', actor: 'Suresh Babu', time: 'Today 09:45', color: '#16A34A' },
    { key: '2', action: 'Position Created', detail: 'Senior Process Engineer', actor: 'Admin', time: 'Today 09:12', color: '#2563EB' },
    { key: '3', action: 'Assignment Updated', detail: 'Ravi Kumar → Prod. Supervisor', actor: 'HR Admin', time: 'Today 08:55', color: '#D97706' },
    { key: '4', action: 'PFC Published', detail: 'Final Assembly PFC v2.0', actor: 'Deepa Krishnan', time: 'Yesterday 17:30', color: '#0891B2' },
    { key: '5', action: 'Measure Linked', detail: 'Cycle Time MP → Assembly SOP', actor: 'Anand Raj', time: 'Yesterday 16:05', color: '#7C3AED' },
    { key: '6', action: 'Ownership Gap Resolved', detail: 'QC Inspector / Chennai L2', actor: 'Org Admin', time: 'Yesterday 14:20', color: '#16A34A' },
];

const draftData = [
    { key: '1', type: 'SOP', title: 'Incoming Material Inspection SOP', ver: 'v1.0', owner: 'Meena S.', modified: '03-11' },
    { key: '2', type: 'PFC', title: 'Packaging Process Flow Chart', ver: 'v2.1', owner: 'Anand R.', modified: '03-10' },
    { key: '3', type: 'ROLE SHEET', title: 'Warehouse Supervisor Role Sheet', ver: 'v1.0', owner: 'Priya N.', modified: '03-09' },
];

/* ── Helper: Type badge colors ── */
const typeBadgeColors: Record<string, { bg: string; text: string }> = {
    SOP: { bg: '#EFF6FF', text: '#1D4ED8' },
    PFC: { bg: '#EFF6FF', text: '#1D4ED8' },
    'ROLE SHEET': { bg: '#FDF4FF', text: '#7E22CE' },
    MEASURE: { bg: '#F0FDF4', text: '#166534' },
    PROCESS: { bg: '#F0FDF4', text: '#166534' },
};

const statusColors: Record<string, { bg: string; text: string; border: string }> = {
    'Under Review': { bg: '#FFFBEB', text: '#92400E', border: '#FDE68A' },
    'Submitted': { bg: '#EFF6FF', text: '#1D4ED8', border: '#BFDBFE' },
};

function TypeBadgeInline({ type }: { type: string }) {
    const c = typeBadgeColors[type] || { bg: '#F1F5F9', text: '#475569' };
    return <span style={{ fontSize: 10, fontWeight: 600, background: c.bg, color: c.text, padding: '2px 6px', borderRadius: 4 }}>{type}</span>;
}

function StatusBadgeInline({ status }: { status: string }) {
    const c = statusColors[status] || { bg: '#F1F5F9', text: '#475569', border: '#E2E8F0' };
    return <span style={{ fontSize: 11, fontWeight: 600, background: c.bg, color: c.text, border: `1px solid ${c.border}`, padding: '2px 8px', borderRadius: 9999 }}>{status}</span>;
}

/* ── Dashboard Component ── */
export function DashboardPage() {
    const { setPageTitle } = useUIStore();
    useEffect(() => { setPageTitle('Enterprise Dashboard'); }, [setPageTitle]);

    const approvalCols = [
        {
            title: 'ID / TYPE',
            dataIndex: 'id',
            key: 'id',
            width: 160,
            render: (_: string, record: typeof approvalData[0]) => (
                <div>
                    <Text style={{ fontFamily: "'JetBrains Mono', monospace", fontSize: 12, color: '#64748B' }}>{record.id}</Text>
                    <br />
                    <TypeBadgeInline type={record.type} />
                </div>
            ),
        },
        {
            title: 'TITLE',
            dataIndex: 'title',
            key: 'title',
            render: (text: string) => <Text strong style={{ fontSize: 13 }}>{text}</Text>,
        },
        {
            title: 'SUBMITTED BY',
            dataIndex: 'submittedBy',
            key: 'submittedBy',
            width: 140,
            render: (name: string) => (
                <Space size={6}>
                    <Avatar size={24} style={{ backgroundColor: '#2563EB', fontSize: 11 }}>{name.split(' ').map(n => n[0]).join('')}</Avatar>
                    <Text style={{ fontSize: 13 }}>{name}</Text>
                </Space>
            ),
        },
        {
            title: 'STEP',
            dataIndex: 'step',
            key: 'step',
            width: 90,
            render: (text: string) => <Text style={{ fontSize: 13, color: '#64748B' }}>{text}</Text>,
        },
        {
            title: 'DUE',
            dataIndex: 'due',
            key: 'due',
            width: 80,
            render: (text: string) => (
                <Space size={4}>
                    <CalendarOutlined style={{ fontSize: 12, color: '#94A3B8' }} />
                    <Text style={{ fontSize: 12, color: '#64748B' }}>{text}</Text>
                </Space>
            ),
        },
        {
            title: 'STATUS',
            dataIndex: 'status',
            key: 'status',
            width: 120,
            render: (status: string) => <StatusBadgeInline status={status} />,
        },
    ];

    const draftCols = [
        {
            title: 'TYPE',
            dataIndex: 'type',
            key: 'type',
            width: 100,
            render: (type: string) => <TypeBadgeInline type={type} />,
        },
        {
            title: 'TITLE',
            dataIndex: 'title',
            key: 'title',
            render: (text: string) => <Text style={{ fontSize: 13, fontWeight: 500 }}>{text}</Text>,
        },
        {
            title: 'VER.',
            dataIndex: 'ver',
            key: 'ver',
            width: 60,
            render: (text: string) => <Text style={{ fontFamily: "'JetBrains Mono', monospace", fontSize: 11, color: '#94A3B8' }}>{text}</Text>,
        },
        {
            title: 'OWNER',
            dataIndex: 'owner',
            key: 'owner',
            width: 100,
            render: (text: string) => <Text style={{ fontSize: 12, color: '#64748B' }}>{text}</Text>,
        },
        {
            title: 'MODIFIED',
            dataIndex: 'modified',
            key: 'modified',
            width: 80,
            render: (text: string) => <Text style={{ fontSize: 12, color: '#94A3B8' }}>{text}</Text>,
        },
    ];

    return (
        <div style={{ maxWidth: 1400, margin: '0 auto' }}>
            {/* Metric Cards Row */}
            <Row gutter={16} style={{ marginBottom: 20 }}>
                <Col span={6}>
                    <Card size="small" style={{ borderRadius: 8 }}>
                        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start' }}>
                            <div>
                                <div style={{ fontSize: 11, fontWeight: 500, textTransform: 'uppercase', color: '#64748B', letterSpacing: '0.05em' }}>PENDING APPROVALS</div>
                                <div style={{ fontSize: 32, fontWeight: 700, color: '#0f172a', marginTop: 4 }}>8</div>
                                <div style={{ fontSize: 11, color: '#94A3B8' }}>Awaiting your action</div>
                            </div>
                            <CheckSquareOutlined style={{ fontSize: 22, color: '#2563EB' }} />
                        </div>
                    </Card>
                </Col>
                <Col span={6}>
                    <Card size="small" style={{ borderRadius: 8 }}>
                        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start' }}>
                            <div>
                                <div style={{ fontSize: 11, fontWeight: 500, textTransform: 'uppercase', color: '#64748B', letterSpacing: '0.05em' }}>OWNERSHIP GAPS</div>
                                <div style={{ fontSize: 32, fontWeight: 700, color: '#DC2626', marginTop: 4 }}>5</div>
                                <div style={{ fontSize: 11, color: '#94A3B8' }}>Critical positions</div>
                            </div>
                            <WarningOutlined style={{ fontSize: 22, color: '#DC2626' }} />
                        </div>
                    </Card>
                </Col>
                <Col span={6}>
                    <Card size="small" style={{ borderRadius: 8 }}>
                        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start' }}>
                            <div>
                                <div style={{ fontSize: 11, fontWeight: 500, textTransform: 'uppercase', color: '#64748B', letterSpacing: '0.05em' }}>ACTIVE SOPs</div>
                                <div style={{ fontSize: 32, fontWeight: 700, color: '#0f172a', marginTop: 4 }}>247</div>
                                <div style={{ fontSize: 11, color: '#94A3B8' }}>Published & effective</div>
                            </div>
                            <FileTextOutlined style={{ fontSize: 22, color: '#0891B2' }} />
                        </div>
                    </Card>
                </Col>
                <Col span={6}>
                    <Card size="small" style={{ borderRadius: 8 }}>
                        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start' }}>
                            <div>
                                <div style={{ fontSize: 11, fontWeight: 500, textTransform: 'uppercase', color: '#64748B', letterSpacing: '0.05em' }}>EXPIRING ASSIGNMENTS</div>
                                <div style={{ fontSize: 32, fontWeight: 700, color: '#D97706', marginTop: 4 }}>3</div>
                                <div style={{ fontSize: 11, color: '#94A3B8' }}>Within 7 days</div>
                            </div>
                            <ClockCircleOutlined style={{ fontSize: 22, color: '#D97706' }} />
                        </div>
                    </Card>
                </Col>
            </Row>

            {/* 2-Column Layout */}
            <Row gutter={20}>
                {/* Left Column (60%) */}
                <Col span={14}>
                    {/* Pending Approvals */}
                    <Card
                        size="small"
                        title={
                            <Space>
                                <CheckSquareOutlined style={{ color: '#2563EB' }} />
                                <span style={{ fontWeight: 600, fontSize: 15, color: '#1e293b' }}>Pending Approvals</span>
                                <Badge count={6} style={{ backgroundColor: '#2563EB' }} />
                            </Space>
                        }
                        extra={<Link style={{ fontSize: 13 }}>View All →</Link>}
                        style={{ borderRadius: 8, marginBottom: 16 }}
                        styles={{ body: { padding: 0 } }}
                    >
                        <Table
                            columns={approvalCols}
                            dataSource={approvalData}
                            pagination={false}
                            size="small"
                            showHeader={true}
                        />
                    </Card>

                    {/* Ownership Gaps */}
                    <Card
                        size="small"
                        title={
                            <Space>
                                <WarningOutlined style={{ color: '#DC2626' }} />
                                <span style={{ fontWeight: 600, fontSize: 15, color: '#1e293b' }}>Ownership Gaps</span>
                                <Badge count={5} style={{ backgroundColor: '#DC2626' }} />
                            </Space>
                        }
                        extra={<Link style={{ fontSize: 13 }}>Resolve All →</Link>}
                        style={{ borderRadius: 8 }}
                        styles={{ body: { padding: 0 } }}
                    >
                        {gapData.map((gap) => (
                            <div key={gap.key} style={{ padding: '12px 16px', borderBottom: '1px solid #F1F5F9', display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start' }}>
                                <div style={{ display: 'flex', gap: 10 }}>
                                    <div style={{ width: 8, height: 8, borderRadius: '50%', background: '#DC2626', marginTop: 5, flexShrink: 0 }} />
                                    <div>
                                        <Text strong style={{ color: '#DC2626', fontSize: 13 }}>{gap.position}</Text>
                                        <br />
                                        <Text style={{ fontSize: 11, color: '#94A3B8' }}>{gap.context}</Text>
                                        <br />
                                        <Text style={{ fontSize: 12, color: '#DC2626' }}>{gap.issue}</Text>
                                    </div>
                                </div>
                                <Tag color="red" style={{ borderRadius: 4, fontSize: 11, fontWeight: 600 }}>{gap.count} affected</Tag>
                            </div>
                        ))}
                    </Card>
                </Col>

                {/* Right Column (40%) */}
                <Col span={10}>
                    {/* Recent Activity */}
                    <Card
                        size="small"
                        title={<span style={{ fontWeight: 600, fontSize: 15, color: '#1e293b' }}>Recent Activity</span>}
                        extra={<Link style={{ fontSize: 13 }}>All Events →</Link>}
                        style={{ borderRadius: 8, marginBottom: 16 }}
                    >
                        <div style={{ display: 'flex', flexDirection: 'column', gap: 16 }}>
                            {activityData.map((act) => (
                                <div key={act.key} style={{ display: 'flex', gap: 10 }}>
                                    <div style={{ width: 8, height: 8, borderRadius: '50%', background: act.color, marginTop: 6, flexShrink: 0 }} />
                                    <div>
                                        <Text strong style={{ fontSize: 13, color: '#0f172a' }}>{act.action}</Text>
                                        <br />
                                        <Text style={{ fontSize: 12, color: '#475569' }}>{act.detail}</Text>
                                        <br />
                                        <Text style={{ fontSize: 11, color: '#94A3B8' }}>{act.actor} · {act.time}</Text>
                                    </div>
                                </div>
                            ))}
                        </div>
                    </Card>

                    {/* Draft Standards */}
                    <Card
                        size="small"
                        title={
                            <Space>
                                <FileTextOutlined style={{ color: '#64748B' }} />
                                <span style={{ fontWeight: 600, fontSize: 15, color: '#1e293b' }}>Draft Standards</span>
                                <Badge count={12} style={{ backgroundColor: '#64748B' }} />
                            </Space>
                        }
                        extra={<Link style={{ fontSize: 13 }}>All Drafts →</Link>}
                        style={{ borderRadius: 8 }}
                        styles={{ body: { padding: 0 } }}
                    >
                        <Table
                            columns={draftCols}
                            dataSource={draftData}
                            pagination={false}
                            size="small"
                        />
                    </Card>
                </Col>
            </Row>
        </div>
    );
}
