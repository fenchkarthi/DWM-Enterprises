import { useQuery } from '@tanstack/react-query';
import { organizationService } from '../services/organization.service';

export const organizationKeys = {
    tree: ['organization', 'tree'] as const,
};

export const useOrganizationTree = () => {
    return useQuery({
        queryKey: organizationKeys.tree,
        queryFn: () => organizationService.getTree(),
    });
};
