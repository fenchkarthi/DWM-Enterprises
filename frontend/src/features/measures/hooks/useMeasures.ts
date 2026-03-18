import { useQuery } from '@tanstack/react-query';
import { measureService } from '../services/measure.service';

export const measureKeys = {
    all: ['measures'] as const,
};

export const useMeasures = () => {
    return useQuery({
        queryKey: measureKeys.all,
        queryFn: () => measureService.list(),
    });
};
