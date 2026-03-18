import React from 'react';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { ConfigProvider } from 'antd';
import enUS from 'antd/locale/en_US';

const queryClient = new QueryClient({
    defaultOptions: {
        queries: {
            refetchOnWindowFocus: false,
            retry: 1,
            staleTime: 1000 * 60 * 5, // 5 minutes
        },
    },
});

export function Providers({ children }: { children: React.ReactNode }) {
    return (
        <QueryClientProvider client={queryClient}>
            <ConfigProvider
                locale={enUS}
                theme={{
                    token: {
                        colorPrimary: '#2563EB', // DWM Blue
                        colorInfo: '#2563EB',
                        borderRadius: 6,
                        fontFamily: 'Inter, sans-serif'
                    }
                }}
            >
                {children}
            </ConfigProvider>
        </QueryClientProvider>
    );
}
