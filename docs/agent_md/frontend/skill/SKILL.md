---
name: dwm-react
description: >
  Use this skill for ALL React code generation in the DWM platform.
  Triggers: any request to create, edit, or scaffold a React component,
  page, hook, service, store, form, table, modal, or feature module.
  This skill governs the complete frontend stack: React 19.2+, TypeScript,
  Ant Design 5.x, TanStack Query, Zustand, React Hook Form, Zod, and Vite.
  Read this file in full before writing any React code.
license: Internal — DWM Platform Project
---

# DWM React Skill Guide — Production Standards

> ABSOLUTE REQUIREMENT: Read this entire file before generating any React code.
> Every rule here is enforced. No exceptions.

---

## 1. TECH STACK (LOCKED — DO NOT DEVIATE)

| Technology       | Version   | Role                              |
|------------------|-----------|-----------------------------------|
| React            | 19.2+     | UI (function components only)     |
| Vite             | 7.0+      | Build tool & dev server           |
| TypeScript       | 5.9+      | Language (strict mode enforced)   |
| Ant Design       | 5.x       | SOLE UI component library         |
| Tailwind CSS     | 4.2+      | Layout & spacing utilities only   |
| TanStack Query   | 5.0+      | Server state management           |
| Zustand          | 5.0+      | Global UI state                   |
| React Hook Form  | 7.71+     | Form management                   |
| Zod              | 4.0+      | Schema validation                 |
| Lucide React     | Latest    | Icons only                        |
| i18next          | Latest    | Internationalization              |
| Axios            | Latest    | HTTP (via @/lib/httpClient only)  |

---

## 2. FOLDER STRUCTURE

Always follow Feature-Based Architecture. Group by feature, not type.

```
src/
  app/                      # Router, global providers, App.tsx, Layout.tsx
  components/               # Shared Ant Design wrappers used across features
  config/
    env.ts                  # Zod-validated env vars (only access point)
    constants.ts            # Named constants — no magic values in code
    permissions.ts          # RBAC permission string registry
  features/
    {feature}/
      components/           # Feature UI components (PascalCase.tsx)
      hooks/                # Feature hooks (useCamelCase.ts)
      services/             # API calls (featureService.ts) — no React imports
      types/                # TS interfaces + Zod schemas (feature.types.ts)
      index.ts              # Public API — ONLY export from here
  hooks/                    # Shared global hooks
  lib/
    httpClient.ts           # Configured axios instance
    logger.ts               # Structured logger
  stores/                   # Zustand global UI stores
  utils/
    formatters.ts           # formatDate, formatCurrency, formatNumber
```

**Rule**: Features are self-contained. Never import from inside another
feature's folder. Only import from `features/{name}/index.ts`.

---

## 3. TYPESCRIPT RULES (STRICT)

```typescript
// ✅ CORRECT
function MyComponent({ title, onClose }: MyComponentProps) { ... }

interface MyComponentProps {
  title: string;
  onClose: () => void;
}

type Status = 'active' | 'inactive' | 'pending'; // string unions — no enums

// ❌ FORBIDDEN
const x: any = ...;                    // No any — use unknown or specific type
enum Status { Active, Inactive }       // No enums
const Comp: React.FC<Props> = ...;     // No React.FC
```

- `tsc --noEmit` must pass with **0 errors** before commit
- All API responses typed with interfaces
- All Zod schemas in `features/{feature}/types/`

---

## 4. ANT DESIGN — MANDATORY COMPONENT USAGE

Ant Design is the **only** UI library. Never use raw HTML where an
Ant Design component exists. Never import from MUI, Radix, Shadcn, or any
other UI library.

### Component Quick Reference

```typescript
// ✅ Correct imports
import {
  Button, Input, InputNumber, Select, DatePicker,
  Table, Tree, TreeSelect, Form, Modal, Drawer,
  Spin, Alert, Steps, Timeline, Tabs, Card,
  Tag, Badge, Breadcrumb, Popconfirm, Empty,
  notification, message, ConfigProvider
} from 'antd';
import type { TableColumnsType, FormProps, SelectProps } from 'antd';
```

### DWM Component Mapping

| UI Need                    | Use This Component             | Key Props                                  |
|----------------------------|--------------------------------|--------------------------------------------|
| Primary action             | `Button type="primary"`        | `loading`, `icon`, `danger`, `disabled`    |
| Text input                 | `Input`                        | `placeholder`, `allowClear`, `prefix`      |
| Number field               | `InputNumber`                  | `min`, `max`, `step`, `precision`          |
| Date field                 | `DatePicker`                   | `format`, `disabledDate`, `showTime`       |
| Dropdown                   | `Select`                       | `options`, `showSearch`, `allowClear`      |
| Multi-select               | `Select mode="multiple"`       | `options`, `maxTagCount`                   |
| Data table                 | `Table`                        | `columns`, `dataSource`, `pagination`      |
| Org hierarchy              | `Tree`                         | `treeData`, `checkable`, `onSelect`        |
| Modal                      | `Modal`                        | `open`, `onOk`, `onCancel`, `footer`       |
| Side panel                 | `Drawer`                       | `open`, `onClose`, `placement`, `width`    |
| Loading state              | `Spin`                         | `spinning`, `tip`                          |
| Error / info banner        | `Alert`                        | `type`, `message`, `description`          |
| Async feedback             | `notification` API             | `notification.success({ message })`        |
| Transient toast            | `message` API                  | `message.success()` / `message.error()`    |
| Approval workflow          | `Steps`                        | `current`, `items`, `status`               |
| Audit trail display        | `Timeline`                     | `items`, `mode`                            |
| Empty state                | `Empty`                        | `description`, `image`                     |
| Destructive confirm        | `Popconfirm`                   | `title`, `onConfirm`, `okText`             |
| Navigation path            | `Breadcrumb`                   | `items`                                    |
| Page sections              | `Tabs`                         | `items`, `activeKey`, `onChange`           |
| Content container          | `Card`                         | `title`, `extra`, `bordered`               |
| Status indicator           | `Tag` / `Badge`                | `color`, `status`                          |
| App shell                  | `Layout` + `Sider`             | `collapsed`, `trigger`                     |

### Ant Design Rules

```typescript
// ✅ App root — always wrap in ConfigProvider
<ConfigProvider locale={enUS} theme={{ token: { colorPrimary: '#1677ff' } }}>
  <App />
</ConfigProvider>

// ✅ Async success/error — use notification API, not inline Alert
notification.success({ message: 'SOP Approved', description: 'Version 3.0 is now active.' });
notification.error({ message: 'Failed', description: error.message });

// ✅ Destructive action — always use Popconfirm
<Popconfirm title="Delete this SOP?" onConfirm={handleDelete} okText="Delete" okType="danger">
  <Button danger>Delete</Button>
</Popconfirm>

// ✅ Server-paginated table — never load all records client-side
<Table
  columns={columns}
  dataSource={data?.items}
  pagination={{
    current: page,
    pageSize: 20,
    total: data?.total,
    onChange: setPage,
    showSizeChanger: true,
  }}
  loading={isLoading}
  rowKey="id"
/>

// ❌ FORBIDDEN
<button onClick={...}>Save</button>           // Use Button
<input type="text" />                          // Use Input
<select>...</select>                           // Use Select
import { TextField } from '@mui/material';     // No MUI
```

---

## 5. FORMS — REACT HOOK FORM + ZOD + ANT DESIGN

Always use React Hook Form with zodResolver. Always define Zod schema first.
Validate BEFORE any API call.

```typescript
// features/sop/types/sop.types.ts
import { z } from 'zod';

export const createSOPSchema = z.object({
  title: z.string().min(1, 'Title is required').max(200),
  process_id: z.string().uuid('Invalid process'),
  effective_from: z.date({ required_error: 'Effective date required' }),
  status: z.union([z.literal('draft'), z.literal('active')]),
});

export type CreateSOPDto = z.infer<typeof createSOPSchema>;
```

```tsx
// features/sop/components/CreateSOPForm.tsx
import { useForm, Controller } from 'react-hook-form';
import { zodResolver } from '@hookform/resolvers/zod';
import { Form, Input, Select, DatePicker, Button } from 'antd';
import { createSOPSchema, type CreateSOPDto } from '../types/sop.types';

function CreateSOPForm({ onSuccess }: CreateSOPFormProps) {
  const { control, handleSubmit, formState: { errors } } = useForm<CreateSOPDto>({
    resolver: zodResolver(createSOPSchema),
  });

  const { mutate, isPending } = useCreateSOP();

  const onSubmit = (data: CreateSOPDto) => mutate(data, { onSuccess });

  return (
    <Form layout="vertical" onFinish={handleSubmit(onSubmit)}>
      <Controller
        name="title"
        control={control}
        render={({ field }) => (
          <Form.Item
            label="SOP Title"
            required
            validateStatus={errors.title ? 'error' : ''}
            help={errors.title?.message}
          >
            <Input {...field} placeholder="Enter SOP title" allowClear />
          </Form.Item>
        )}
      />
      <Button type="primary" htmlType="submit" loading={isPending}>
        Create SOP
      </Button>
    </Form>
  );
}
```

---

## 6. SERVER STATE — TANSTACK QUERY

```typescript
// features/sop/hooks/useSOP.ts
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { sopService } from '../services/sopService';
import { notification } from 'antd';

// Query keys as constants — always in types file
export const SOP_KEYS = {
  all: (tenantId: string) => ['sops', tenantId] as const,
  list: (tenantId: string, filters: SOPFilters) => ['sops', tenantId, filters] as const,
  detail: (id: string) => ['sops', id] as const,
};

export function useSOPs(tenantId: string, filters: SOPFilters) {
  return useQuery({
    queryKey: SOP_KEYS.list(tenantId, filters),
    queryFn: ({ signal }) => sopService.getAll(tenantId, filters, signal),
    staleTime: 1000 * 60 * 5,
  });
}

export function useApproveSOP() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: sopService.approve,
    onSuccess: (_, variables) => {
      queryClient.invalidateQueries({ queryKey: SOP_KEYS.all(variables.tenantId) });
      notification.success({ message: 'SOP Approved', description: 'Version is now active.' });
    },
    onError: (error: AppError) => {
      notification.error({ message: 'Approval Failed', description: error.message });
    },
  });
}

// ❌ FORBIDDEN — never wrap in try-catch
try {
  const { data } = useQuery(...); // This crashes React
} catch {}
```

---

## 7. GLOBAL UI STATE — ZUSTAND

```typescript
// stores/useLayoutStore.ts
import { create } from 'zustand';

interface LayoutState {
  sidebarCollapsed: boolean;
  activeDrawer: string | null;
  toggleSidebar: () => void;
  openDrawer: (id: string) => void;
  closeDrawer: () => void;
}

export const useLayoutStore = create<LayoutState>((set) => ({
  sidebarCollapsed: false,
  activeDrawer: null,
  toggleSidebar: () => set((s) => ({ sidebarCollapsed: !s.sidebarCollapsed })),
  openDrawer: (id) => set({ activeDrawer: id }),
  closeDrawer: () => set({ activeDrawer: null }),
}));

// ❌ FORBIDDEN
// Never store API/server data in Zustand
// Never put useQuery results into a Zustand store
```

---

## 8. API SERVICES LAYER

```typescript
// features/sop/services/sopService.ts
// Pure async functions. No React imports. No try-catch.

import { httpClient } from '@/lib/httpClient';
import type { PaginatedResponse, ApiResponse } from '@/types/api.types';
import type { SOP, SOPFilters, CreateSOPDto } from '../types/sop.types';

export const sopService = {
  getAll: (tenantId: string, filters: SOPFilters, signal: AbortSignal) =>
    httpClient
      .get<PaginatedResponse<SOP>>('/api/v1/standardization/sops', {
        params: { ...filters, tenant_id: tenantId },
        signal,
      })
      .then((r) => r.data),

  getById: (id: string, signal: AbortSignal) =>
    httpClient
      .get<ApiResponse<SOP>>(`/api/v1/standardization/sops/${id}`, { signal })
      .then((r) => r.data),

  create: (tenantId: string, dto: CreateSOPDto) =>
    httpClient
      .post<ApiResponse<SOP>>('/api/v1/standardization/sops', { ...dto, tenant_id: tenantId })
      .then((r) => r.data),

  approve: ({ sopId, tenantId }: { sopId: string; tenantId: string }) =>
    httpClient
      .post<ApiResponse<SOP>>(`/api/v1/governance/approvals/sops/${sopId}`, { tenant_id: tenantId })
      .then((r) => r.data),
};
```

---

## 9. ACCESS CONTROL — RBAC + ABAC

```tsx
// Every protected route
<ProtectedRoute permission="sops:read">
  <SOPListPage />
</ProtectedRoute>

// Hiding UI elements
<PermissionGate permission="sops:approve">
  <Button type="primary" onClick={handleApprove}>Approve SOP</Button>
</PermissionGate>

// ABAC inner gate — attribute conditions
<AbilityGate condition={isDraft(sop) && isOwner(sop, currentUser)}>
  <Button onClick={handleEdit}>Edit</Button>
</AbilityGate>

// Permission string registry — src/config/permissions.ts
export const PERMISSIONS = {
  SOPS_READ:     'sops:read',
  SOPS_CREATE:   'sops:create',
  SOPS_APPROVE:  'sops:approve',
  PROCESSES_READ: 'processes:read',
  MEASURES_READ:  'measures:read',
  GOVERNANCE_APPROVE: 'governance:approve',
} as const;
```

---

## 10. ERROR HANDLING

```tsx
// ✅ Server state errors — from TanStack Query state only
function SOPList() {
  const { data, isLoading, isError, error } = useSOPs(tenantId, filters);

  if (isLoading) return <Spin spinning tip="Loading SOPs..." />;
  if (isError)   return <Alert type="error" message="Failed to load SOPs" description={error.message} />;
  if (!data?.items.length) return <Empty description="No SOPs found" />;

  return <Table columns={columns} dataSource={data.items} rowKey="id" />;
}

// ✅ Non-query async (WebSocket, subscriptions) — in custom hooks only
function useSOPEventStream(tenantId: string) {
  useEffect(() => {
    let ws: WebSocket;
    try {
      ws = new WebSocket(`${env.WS_URL}/events?tenant=${tenantId}`);
      ws.onmessage = (e) => handleEvent(JSON.parse(e.data));
      ws.onerror = (e) => logger.error('WS error', e);
    } catch (err) {
      logger.error('WS connection failed', err);
    }
    return () => ws?.close();
  }, [tenantId]);
}

// ✅ Logging — always use logger, never console
import { logger } from '@/lib/logger';
logger.info('SOP approved', { sopId, version });
logger.error('Approval failed', { error });
```

---

## 11. SHARED HOOKS & UTILS

```typescript
// Available global hooks — import from @/hooks/
import { useDebounce }       from '@/hooks/useDebounce';
import { useMediaQuery }     from '@/hooks/useMediaQuery';
import { useNetworkStatus }  from '@/hooks/useNetworkStatus';
import { usePageTitle }      from '@/hooks/usePageTitle';
import { useCurrentTenant }  from '@/hooks/useCurrentTenant';

// Available formatters — import from @/utils/formatters
import {
  formatDate,        // formatDate(date, 'DD MMM YYYY')
  formatCurrency,    // formatCurrency(1234.5, 'USD')
  formatNumber,      // formatNumber(99000)
  formatFileSize,    // formatFileSize(1048576) → '1 MB'
} from '@/utils/formatters';

// Constants — never use magic values
import { PAGE_SIZE, DATE_FORMAT, TENANT_HEADER } from '@/config/constants';
```

---

## 12. COMPONENT PATTERNS

### Page Component Pattern

```tsx
// features/sop/components/SOPListPage.tsx
import { useState } from 'react';
import { Button, Table, Input, Tag, Breadcrumb, Card } from 'antd';
import { PlusIcon, SearchIcon } from 'lucide-react';
import { useSOPs } from '../hooks/useSOP';
import { useCurrentTenant } from '@/hooks/useCurrentTenant';
import { PermissionGate } from '@/components/PermissionGate';
import { PERMISSIONS } from '@/config/permissions';
import { usePageTitle } from '@/hooks/usePageTitle';

export function SOPListPage() {
  usePageTitle('Standard Operating Procedures');
  const { tenantId } = useCurrentTenant();
  const [page, setPage] = useState(1);
  const [search, setSearch] = useState('');

  const { data, isLoading, isError, error } = useSOPs(tenantId, { page, search });

  const columns: TableColumnsType<SOP> = [
    { title: 'Title', dataIndex: 'title', sorter: true },
    { title: 'Process', dataIndex: 'process_name' },
    {
      title: 'Status',
      dataIndex: 'status',
      render: (status) => (
        <Tag color={status === 'active' ? 'green' : 'orange'}>
          {status.toUpperCase()}
        </Tag>
      ),
    },
    { title: 'Version', dataIndex: 'version_no' },
    { title: 'Effective From', dataIndex: 'effective_from',
      render: (d) => formatDate(d, 'DD MMM YYYY') },
  ];

  if (isError) return <Alert type="error" message={error.message} />;

  return (
    <div className="flex flex-col gap-4 p-6">
      <Breadcrumb items={[{ title: 'Standardization' }, { title: 'SOPs' }]} />

      <Card>
        <div className="flex items-center justify-between mb-4">
          <Input
            prefix={<SearchIcon size={16} />}
            placeholder="Search SOPs..."
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            className="w-80"
            allowClear
          />
          <PermissionGate permission={PERMISSIONS.SOPS_CREATE}>
            <Button type="primary" icon={<PlusIcon size={16} />}>
              New SOP
            </Button>
          </PermissionGate>
        </div>

        <Table
          columns={columns}
          dataSource={data?.items}
          loading={isLoading}
          rowKey="id"
          pagination={{
            current: page,
            pageSize: 20,
            total: data?.total,
            onChange: setPage,
            showTotal: (total) => `${total} SOPs`,
          }}
        />
      </Card>
    </div>
  );
}
```

### Modal Form Pattern

```tsx
function ApproveSOPModal({ sopId, open, onClose }: ApproveSOPModalProps) {
  const { mutate, isPending } = useApproveSOP();

  return (
    <Modal
      title="Approve SOP"
      open={open}
      onCancel={onClose}
      onOk={() => mutate({ sopId, tenantId }, { onSuccess: onClose })}
      okText="Approve"
      okButtonProps={{ loading: isPending }}
      destroyOnHidden
    >
      <Alert
        type="warning"
        message="This will activate the SOP for all assigned positions."
        className="mb-4"
      />
    </Modal>
  );
}
```

---

## 13. SECURITY

- Auth tokens in **`sessionStorage`** only — never `localStorage` or Zustand
- All user input validated with **Zod** before any API call
- Rich text / HTML input sanitized with **DOMPurify**
- Env vars accessed **only via `src/config/env.ts`** (Zod-validated at startup)
- `npm audit` before every release — 0 high/critical vulnerabilities allowed

---

## 14. I18N

```tsx
import { useTranslation } from 'react-i18next';

function SOPHeader() {
  const { t } = useTranslation('sop');
  return <h1>{t('sop.list.title')}</h1>;
}

// ❌ FORBIDDEN — no hardcoded UI strings
<Button>Approve SOP</Button>

// ✅ CORRECT
<Button>{t('sop.actions.approve')}</Button>
```

---

## 15. ABSOLUTE PROHIBITIONS

| ❌ Never Do This |
|---|
| Use raw `<button>`, `<input>`, `<select>`, `<form>` where Ant Design exists |
| Import from MUI, Radix, Shadcn, or any UI library other than `antd` |
| Use `any` in TypeScript |
| Use `enum` — use string unions |
| Use `React.FC` |
| Wrap `useQuery` / `useMutation` in `try-catch` |
| Store server/API data in Zustand |
| Import axios directly — always use `@/lib/httpClient` |
| Use `console.log` — always use `logger.*` |
| Access env vars directly — always use `env.ts` |
| Hardcode UI strings — always use i18n keys |
| Import from inside another feature's folder |
| Use magic numbers or strings — use named constants |
| Load all records client-side — always use server pagination |

---

## 16. PRODUCTION CHECKLIST

Before marking any feature complete:

- [ ] `tsc --noEmit` — 0 errors
- [ ] All UI via Ant Design — no raw HTML elements
- [ ] All async states handled: loading (`Spin`), error (`Alert`), empty (`Empty`)
- [ ] Forms use React Hook Form + Zod — validation fires before API call
- [ ] Server state via TanStack Query — no `try-catch` on queries
- [ ] RBAC (`PermissionGate`) applied to all privileged actions
- [ ] All strings use i18n keys — no hardcoded text
- [ ] No `any`, no `enum`, no `React.FC`
- [ ] `npm audit` — 0 high/critical vulnerabilities
- [ ] Responsive: tested at 375px, 768px, 1024px, 1440px
- [ ] WCAG 2.1 AA: labels, aria attributes, keyboard navigation

---

## 17. RELATIONSHIP TO PROJECT DOCS

This skill implements the frontend layer defined in:

- `STANDARDS.md` — project-wide rules
- `DWM-1_2_UX_Specification.md` — screen designs and user flows
- `DWM-1_2_Data_Contracts.md` — API request/response shapes
- `DWM-1_2_Event_Schema.md` — events consumed for real-time UI updates
- `DWM-1_2_Functional_Specification.md` — feature behaviour rules

---

*DWM React Skill v1.0.0 — Ant Design 5.x | React 19 | TypeScript Strict*
