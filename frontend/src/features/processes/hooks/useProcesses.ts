import { useQuery } from '@tanstack/react-query';
import { processService } from '../services/process.service';

export const processKeys = {
    all: ['processes'] as const,
};

export const useProcesses = () => {
    return useQuery({
        queryKey: processKeys.all,
        queryFn: () => processService.list(),
    });
};
