import { useQuery } from '@tanstack/react-query';
import { assignmentService } from '../services/assignment.service';

export const assignmentKeys = {
    all: ['assignments'] as const,
};

export const useAssignments = () => {
    return useQuery({
        queryKey: assignmentKeys.all,
        queryFn: () => assignmentService.list(),
    });
};
