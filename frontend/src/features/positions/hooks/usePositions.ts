import { useQuery } from '@tanstack/react-query';
import { positionService } from '../services/position.service';

export const positionKeys = {
    all: ['positions'] as const,
    list: (orgUnitId?: string) => [...positionKeys.all, { orgUnitId }] as const,
};

export const usePositions = (orgUnitId?: string) => {
    return useQuery({
        queryKey: positionKeys.list(orgUnitId),
        queryFn: () => positionService.list(orgUnitId),
    });
};
