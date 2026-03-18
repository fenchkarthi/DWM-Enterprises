import { create } from 'zustand';
import { persist } from 'zustand/middleware';
import { GlobalContextState } from '@/types';

interface ContextStore extends GlobalContextState {
    setSite: (id: string, name: string) => void;
    setDept: (id: string | null, name: string | null) => void;
    setLine: (id: string | null, name: string | null) => void;
    setShift: (shift: string | null) => void;
    getDimensions: () => Record<string, string>;
}

export const useContextStore = create<ContextStore>()(
    persist(
        (set, get) => ({
            // Defaults defined in mock spec: Chennai / Assembly / Line 1 / Day
            siteId: 'org-site-chn',
            siteName: 'Chennai Site',
            deptId: 'org-dept-asm',
            deptName: 'Assembly Department',
            lineId: 'org-line-1',
            lineName: 'Assembly Line 1',
            shift: 'Day',

            setSite: (id, name) => set({ siteId: id, siteName: name, deptId: null, deptName: null, lineId: null, lineName: null }),
            setDept: (id, name) => set({ deptId: id, deptName: name, lineId: null, lineName: null }),
            setLine: (id, name) => set({ lineId: id, lineName: name }),
            setShift: (shift) => set({ shift }),

            getDimensions: () => {
                const state = get();
                const dims: Record<string, string> = {};
                if (state.siteId) dims.site = state.siteId;
                if (state.deptId) dims.department = state.deptId;
                if (state.lineId) dims.line = state.lineId;
                if (state.shift) dims.shift = state.shift;
                return dims;
            }
        }),
        {
            name: 'dwm-context-storage',
        }
    )
);
