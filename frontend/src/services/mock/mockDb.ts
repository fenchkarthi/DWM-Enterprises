import { mockOrgUnits, mockPositions, mockPeople, mockAssignments, mockProcesses, mockSOPs } from './seed';

export const mockDb = {
    orgUnits: {
        list: () => [...mockOrgUnits],
        getTree: () => {
            // Build a simple tree for the mock
            const map = new Map();
            mockOrgUnits.forEach(ou => map.set(ou.org_unit_id, { ...ou, children: [] }));
            const tree: any[] = [];
            map.forEach(ou => {
                if (ou.parent_id) {
                    map.get(ou.parent_id)?.children.push(ou);
                } else {
                    tree.push(ou);
                }
            });
            return tree;
        }
    },
    positions: {
        list: () => {
            return mockPositions.map(pos => ({
                ...pos,
                orgUnitName: mockOrgUnits.find(o => o.org_unit_id === pos.org_unit_id)?.name,
            }));
        }
    },
    people: {
        list: () => mockPeople
    },
    assignments: {
        list: () => {
            return mockAssignments.map(asn => ({
                ...asn,
                personName: mockPeople.find(p => p.id === asn.person_id)?.full_name,
                positionName: mockPositions.find(p => p.position_id === asn.position_id)?.title
            }));
        }
    },
    processes: {
        list: () => mockProcesses
    },
    sops: {
        list: () => mockSOPs
    }
};
