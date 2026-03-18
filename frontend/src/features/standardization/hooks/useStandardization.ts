import { useQuery } from '@tanstack/react-query';
import { standardizationService } from '../services/standardization.service';

export const standardizationKeys = {
    sops: ['standardization', 'sops'] as const,
};

export const useSOPs = () => {
    return useQuery({
        queryKey: standardizationKeys.sops,
        queryFn: () => standardizationService.listSOPs(),
    });
};
