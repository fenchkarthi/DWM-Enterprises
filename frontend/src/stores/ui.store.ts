import { create } from 'zustand';

interface UIState {
    sidebarCollapsed: boolean;
    toggleSidebar: () => void;
    setSidebarCollapsed: (val: boolean) => void;

    pageTitle: string;
    setPageTitle: (title: string) => void;

    selectedPreviewId: string | null;
    setSelectedPreviewId: (id: string | null) => void;
}

export const useUIStore = create<UIState>((set) => ({
    sidebarCollapsed: false,
    toggleSidebar: () => set((state) => ({ sidebarCollapsed: !state.sidebarCollapsed })),
    setSidebarCollapsed: (val) => set({ sidebarCollapsed: val }),

    pageTitle: 'DWM Platform',
    setPageTitle: (title) => set({ pageTitle: title }),

    selectedPreviewId: null,
    setSelectedPreviewId: (id) => set({ selectedPreviewId: id }),
}));
