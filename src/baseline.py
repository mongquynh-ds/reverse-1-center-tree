# Module cài đặt 3 chiến lược phân bổ ngân sách đối chứng (Chương 4 - Phụ lục B.1)
from collections import deque
from typing import Dict, List, Tuple


def evaluate_tree_dmax(
    root_id: int,
    node_weights: Dict[int, float],
    children_map: Dict[int, List[Tuple[str, int]]],
    edge_lengths: Dict[str, float],
) -> Tuple[float, int, Dict[int, float]]:
    """
    Tính độ trễ d(v, v*) và chỉ số nghẽn lớn nhất D_max = max w_v * d(v, v*)
    trên đồ thị cây định hướng từ gốc root_id bằng duyệt BFS O(n).
    """
    dist = {root_id: 0.0}
    queue = deque([root_id])
    while queue:
        u = queue.popleft()
        for eid, v in children_map.get(u, []):
            dist[v] = dist[u] + edge_lengths[eid]
            queue.append(v)

    best_node = root_id
    d_max = 0.0
    for v, d_val in dist.items():
        if v == root_id:
            continue
        wd = node_weights[v] * d_val
        if wd > d_max:
            d_max = wd
            best_node = v
    return d_max, best_node, dist


def _build_tree_helpers(edges_records: List[dict]):
    """Xây dựng bảng tra cứu nhánh con, cạnh cha và thông số độ dài/trần rút ngắn."""
    children_map: Dict[int, List[Tuple[str, int]]] = {}
    parent_edge: Dict[int, Tuple[int, str]] = {}
    lengths: Dict[str, float] = {}
    x_bars: Dict[str, float] = {}

    for row in edges_records:
        eid = str(row["edge_id"])
        u, v = int(row["parent"]), int(row["child"])
        children_map.setdefault(u, []).append((eid, v))
        parent_edge[v] = (u, eid)
        lengths[eid] = float(row["l_e"])
        x_bars[eid] = float(row["x_bar"])
    return children_map, parent_edge, lengths, x_bars


def solve_uniform_allocation(
    root_id: int,
    node_weights: Dict[int, float],
    edges_records: List[dict],
    budget: float,
) -> Tuple[float, Dict[str, float], float]:
    """
    Chiến lược đối chứng 1 — Chia đều theo tỷ lệ tiềm năng (Proportional Uniform):
    Rải ngân sách B tỷ lệ thuận với giới hạn rút ngắn x_bar_e của từng tuyến cáp.
    """
    children_map, _, lengths, x_bars = _build_tree_helpers(edges_records)
    total_xbar = sum(x_bars.values())
    ratio = min(1.0, budget / total_xbar) if total_xbar > 0 else 0.0

    reductions = {}
    new_lengths = {}
    for eid, xb in x_bars.items():
        x_e = ratio * xb
        reductions[eid] = x_e
        new_lengths[eid] = lengths[eid] - x_e

    d_max, _, _ = evaluate_tree_dmax(root_id, node_weights, children_map, new_lengths)
    return d_max, reductions, sum(reductions.values())


def solve_greedy_longest_edge(
    root_id: int,
    node_weights: Dict[int, float],
    edges_records: List[dict],
    budget: float,
) -> Tuple[float, Dict[str, float], float]:
    """
    Chiến lược đối chứng 2 — Tham lam theo tuyến cáp trễ nhất (Greedy Longest-Edge):
    Ưu tiên rút ngắn kịch trần các tuyến cáp có độ trễ ban đầu l_e lớn nhất trước.
    """
    children_map, _, lengths, x_bars = _build_tree_helpers(edges_records)
    sorted_eids = sorted(lengths.keys(), key=lambda e: lengths[e], reverse=True)

    rem_budget = float(budget)
    reductions = {eid: 0.0 for eid in lengths}
    new_lengths = lengths.copy()

    for eid in sorted_eids:
        if rem_budget <= 1e-12:
            break
        take = min(x_bars[eid], rem_budget)
        reductions[eid] = take
        new_lengths[eid] -= take
        rem_budget -= take

    d_max, _, _ = evaluate_tree_dmax(root_id, node_weights, children_map, new_lengths)
    return d_max, reductions, sum(reductions.values())


def solve_greedy_bottleneck_path(
    root_id: int,
    node_weights: Dict[int, float],
    edges_records: List[dict],
    budget: float,
    num_steps: int = 1000,
) -> Tuple[float, Dict[str, float], float]:
    """
    Chiến lược đối chứng 3 — Tham lam theo nhánh nút nghẽn (Greedy Bottleneck-Path):
    Ở mỗi bước nhảy ngân sách nhỏ, tìm cụm máy chủ đang đạt w_v * d(v, v*) lớn nhất
    và đầu tư rút ngắn tuyến cáp đang có độ trễ lớn nhất trên đường đi từ v* tới nút đó.
    """
    children_map, parent_edge, lengths, x_bars = _build_tree_helpers(edges_records)
    rem_budget = float(budget)
    step_size = max(1e-3, budget / float(num_steps)) if budget > 0 else 0.0

    reductions = {eid: 0.0 for eid in lengths}
    rem_xbar = x_bars.copy()
    new_lengths = lengths.copy()

    while rem_budget > 1e-12:
        _, b_node, _ = evaluate_tree_dmax(root_id, node_weights, children_map, new_lengths)

        # Truy ngược các tuyến cáp còn dư địa nâng cấp trên đường đi từ gốc tới b_node
        path_reducible = []
        curr = b_node
        while curr != root_id and curr in parent_edge:
            p_node, eid = parent_edge[curr]
            if rem_xbar[eid] > 1e-12:
                path_reducible.append(eid)
            curr = p_node

        # Nút nghẽn hiện tại đã chạm sàn vật lý toàn bộ đường đi -> không thể giảm D_max thêm
        if not path_reducible:
            break

        # Chọn tuyến cáp đang có độ trễ hiện hành lớn nhất trên đường đi nghẽn
        target_eid = max(path_reducible, key=lambda e: new_lengths[e])
        take = min(step_size, rem_xbar[target_eid], rem_budget)
        reductions[target_eid] += take
        rem_xbar[target_eid] -= take
        new_lengths[target_eid] -= take
        rem_budget -= take

    d_max, _, _ = evaluate_tree_dmax(root_id, node_weights, children_map, new_lengths)
    return d_max, reductions, sum(reductions.values())