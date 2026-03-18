from typing import List
from dwm_shared.utils.exceptions import ValidationError
from .schemas import PFCCanvasUpdate

class PFCValidator:
    def validate(self, canvas: PFCCanvasUpdate) -> dict:
        nodes = {n.client_id: n for n in canvas.nodes}
        connectors = canvas.connectors
        
        start_nodes = [n for n in canvas.nodes if n.node_type == "START"]
        if len(start_nodes) != 1:
            raise ValidationError("PFC must have exactly one START node.", details={"count": len(start_nodes)})
            
        start_id = start_nodes[0].client_id
        
        end_nodes = [n for n in canvas.nodes if n.node_type == "END"]
        if len(end_nodes) < 1:
            raise ValidationError("PFC must have at least one END node.")

        # Build adjacency graph
        adj = {n_id: [] for n_id in nodes}
        in_degree = {n_id: 0 for n_id in nodes}
        
        for c in connectors:
            if c.source_client_id in adj and c.target_client_id in adj:
                adj[c.source_client_id].append(c.target_client_id)
                in_degree[c.target_client_id] += 1
                
        # 3. Reachability from Start
        visited = set()
        stack = [start_id]
        while stack:
            curr = stack.pop()
            if curr not in visited:
                visited.add(curr)
                stack.extend(adj[curr])
                
        unreachable = [n for n in nodes if n not in visited and nodes[n].node_type != "ARTIFACT"]
        if unreachable:
            raise ValidationError("All process steps must be reachable from START.", details={"unreachable": unreachable})

        # Cycle detection (simplistic for demo)
        def detect_cycle(node, path_visited):
            path_visited.add(node)
            for neighbor in adj[node]:
                if neighbor in path_visited:
                    # Found cycle, check if Decision node exists in path
                    has_decision = any(nodes[n].node_type == "DECISION" for n in path_visited)
                    if not has_decision:
                        raise ValidationError("Cycles must contain a DECISION node for conditional breaking.")
                else:
                    detect_cycle(neighbor, path_visited.copy())
                    
        detect_cycle(start_id, set())
        
        return {"valid": True}
