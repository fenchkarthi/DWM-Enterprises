import { createBrowserRouter, Navigate } from 'react-router-dom';
import { LoginPage } from './LoginPage';
import { AuthGuard } from './AuthGuard';
import { AppShell } from '@/components/layout/AppShell';

// Lazy load feature pages later, for now we will just use placeholders
import { DashboardPage } from '@/pages/DashboardPage';
import { OrganizationPage } from '@/features/organization/pages/OrganizationPage';
import { PositionsPage } from '@/features/positions/pages/PositionsPage';
import { RoleSheetsPage } from '@/pages/RoleSheetsPage';
import { RoleSheetEditor } from '@/features/rolesheets/pages/RoleSheetEditor';
import { PeoplePage } from '@/features/people/pages/PeoplePage';
import { AssignmentConsolePage } from '@/features/assignments/pages/AssignmentConsolePage';
import { ProcessRegistryPage } from '@/features/processes/pages/ProcessRegistryPage';
import { StandardizationHub } from '@/features/standardization/pages/StandardizationHub';
import { MeasuresFramework } from '@/features/measures/pages/MeasuresFramework';
import { ApprovalInbox } from '@/features/governance/pages/ApprovalInbox';
import { NotificationsPage } from '@/features/governance/pages/NotificationsPage';
import { AuditHistory } from '@/features/audit/pages/AuditHistory';

export const router = createBrowserRouter([
    {
        path: '/login',
        element: <LoginPage />
    },
    {
        path: '/',
        element: (
            <AuthGuard>
                <AppShell />
            </AuthGuard>
        ),
        children: [
            { path: '', element: <DashboardPage /> },
            { path: 'organization', element: <OrganizationPage /> },
            { path: 'positions', element: <PositionsPage /> },
            { path: 'role-sheets', element: <RoleSheetsPage /> },
            { path: 'role-sheets/:id', element: <RoleSheetEditor /> },
            { path: 'people', element: <PeoplePage /> },
            { path: 'assignments', element: <AssignmentConsolePage /> },
            { path: 'processes', element: <ProcessRegistryPage /> },
            { path: 'standards', element: <StandardizationHub /> },
            { path: 'measures', element: <MeasuresFramework /> },
            { path: 'approvals', element: <ApprovalInbox /> },
            { path: 'notifications', element: <NotificationsPage /> },
            { path: 'audit', element: <AuditHistory /> },
            { path: 'admin', element: <div className="p-6">Administration Placeholder</div> },
            { path: '*', element: <Navigate to="/" replace /> }
        ]
    }
]);
