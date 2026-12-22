"""Unmodified functions from Mimecast sbom-graph tasks.py, lines 628-755. See LICENSE."""
from __future__ import annotations
from collections import defaultdict
def _propagate(
    direct_scores: dict[str, float],
    children: dict[str, list[str]],
    alpha: float,
    decay: float,
    max_depth: int,  # noqa: ARG001  # pylint: disable=unused-argument
) -> tuple[dict[str, float], dict[str, float], dict[str, float], dict[str, int]]:
    """Bottom-up propagation of inherited risk.

    Returns four dicts keyed by purl:
    - effective_score
    - inherited_score
    - min_path_score
    - dep_count
    """
    all_purls = set(direct_scores.keys())
    effective: dict[str, float] = {}
    inherited: dict[str, float] = {}
    min_path: dict[str, float] = {}
    dep_counts: dict[str, int] = {}

    topo_order = _reverse_topological_sort(all_purls, children)

    for purl in topo_order:
        ds = direct_scores.get(purl, 5.0)
        deps = children.get(purl, [])
        scored_deps = [d for d in deps if d in direct_scores]

        if not scored_deps:
            effective[purl] = ds
            inherited[purl] = 0.0
            min_path[purl] = ds
            dep_counts[purl] = 0
            continue

        weighted_sum = 0.0
        weight_total = 0.0
        local_min = ds
        total_dep_count = 0

        for dep_purl in scored_deps:
            dep_eff = effective.get(dep_purl, direct_scores.get(dep_purl, 5.0))
            dep_min = min_path.get(dep_purl, direct_scores.get(dep_purl, 5.0))
            dep_dep_count = dep_counts.get(dep_purl, 0)

            w = decay
            weighted_sum += w * dep_eff
            weight_total += w
            local_min = min(local_min, dep_min)
            total_dep_count += 1 + dep_dep_count

        inh = weighted_sum / weight_total if weight_total > 0 else 0.0
        eff = alpha * ds + (1 - alpha) * inh

        effective[purl] = round(eff, 2)
        inherited[purl] = round(inh, 2)
        min_path[purl] = round(local_min, 2)
        dep_counts[purl] = total_dep_count

    return effective, inherited, min_path, dep_counts


def _reverse_topological_sort(
    nodes: set[str],
    children: dict[str, list[str]],
) -> list[str]:
    """Compute reverse topological order (leaves first) using Kahn's algorithm.

    Handles cycles gracefully by processing remaining nodes in arbitrary
    order after all acyclic nodes are exhausted.
    """
    in_degree: dict[str, int] = {n: 0 for n in nodes}
    for parent, deps in children.items():
        if parent not in nodes:
            continue
        for dep in deps:
            if dep in nodes:
                in_degree.setdefault(dep, 0)
                in_degree[parent] = in_degree.get(parent, 0)

    reverse_children: dict[str, list[str]] = defaultdict(list)
    for parent, deps in children.items():
        for dep in deps:
            if dep in nodes and parent in nodes:
                reverse_children[dep].append(parent)

    in_degree_fwd: dict[str, int] = {n: 0 for n in nodes}
    for parent in nodes:
        for dep in children.get(parent, []):
            if dep in nodes:
                in_degree_fwd[parent] = in_degree_fwd.get(parent, 0) + 0
                in_degree_fwd[dep] = in_degree_fwd.get(dep, 0)

    out_degree: dict[str, int] = {n: 0 for n in nodes}
    for parent in nodes:
        for dep in children.get(parent, []):
            if dep in nodes:
                out_degree[parent] = out_degree.get(parent, 0) + 1

    in_deg: dict[str, int] = {n: 0 for n in nodes}
    for parent in nodes:
        for dep in children.get(parent, []):
            if dep in nodes:
                in_deg[dep] = in_deg.get(dep, 0) + 1

    queue: list[str] = [n for n in nodes if out_degree.get(n, 0) == 0]
    result: list[str] = []
    visited: set[str] = set()

    while queue:
        node = queue.pop(0)
        if node in visited:
            continue
        visited.add(node)
        result.append(node)

        for parent in reverse_children.get(node, []):
            if parent in visited:
                continue
            out_degree[parent] = out_degree.get(parent, 1) - 1
            if out_degree[parent] <= 0:
                queue.append(parent)

    for n in nodes:
        if n not in visited:
            result.append(n)

    return result
