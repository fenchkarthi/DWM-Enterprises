import { useQuery } from '@tanstack/react-query';
import { personService } from '../services/person.service';

export const peopleKeys = {
    all: ['people'] as const,
    list: (orgUnitId?: string) => [...peopleKeys.all, { orgUnitId }] as const,
};

export const usePeople = (orgUnitId?: string) => {
    return useQuery({
        queryKey: peopleKeys.list(orgUnitId),
        queryFn: () => personService.list(orgUnitId),
    });
};
