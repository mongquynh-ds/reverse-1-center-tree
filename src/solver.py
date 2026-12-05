# Cài đặt OOP, Thủ tục ManipulateData (Giải thuật 3) & Giải thuật 4 (Mục 3.6.1)
import math
from fractions import Fraction


class Node:
    """Đại diện cho một đỉnh v trong cây có trọng số T."""

    def __init__(self, node_id, weight, label=None, group=None):
        self.id = node_id
        self.weight = weight            # Trọng số w_v
        self.label = label or str(node_id)
        self.group = group              # Nhóm nghiệp vụ (dùng cho Chương 4)
        self.parent = None              # Đỉnh cha
        self.edge_from_parent = None    # Cạnh nối từ đỉnh cha đến v
        self.out_edges = []             # Danh sách cạnh đi ra (từ gốc ra lá)
        self.dist = 0                   # Khoảng cách d(v, v*)
        self.wd = 0                     # Khoảng cách có trọng số w_v * d(v, v*)


class Edge:
    """Đại diện cho một cạnh có hướng e = (u -> v) trong cây T."""

    def __init__(self, edge_id, tail_node, head_node, length, x_bar):
        self.id = edge_id
        self.tail = tail_node           # Đỉnh đuôi (gần gốc v* hơn)
        self.head = head_node           # Đỉnh ngọn h^e (xa gốc v* hơn)
        self.length = length            # Độ dài hiện tại l_e
        self.initial_length = length    # Độ dài ban đầu để đối chiếu
        self.x_bar = x_bar              # Giới hạn rút ngắn còn lại x_bar_e
        self.initial_x_bar = x_bar      # Giới hạn rút ngắn ban đầu

        # Thuộc tính trạng thái phục vụ từng nhánh con T_e
        self.rep_node = None            # Nút đại diện v_e (Mệnh đề 3.1)
        self.delta_e = math.inf         # Ngưỡng đổi ngôi nội bộ Delta_e (Mệnh đề 3.3)
        self.gamma_node = None          # Nút kế nhiệm Gamma(v_e)

    @property
    def reduction_used(self):
        """Lượng độ dài x_e đã được rút ngắn trên cạnh e."""
        return self.initial_length - self.length


class WeightedTree:
    """Cấu trúc đồ thị cây có trọng số T = (V, E) định hướng từ gốc v*."""

    def __init__(self, root_id, root_weight=0, use_exact=False, root_label=None):
        self.use_exact = use_exact
        self.zero = Fraction(0) if use_exact else 0.0
        self.root_id = root_id
        self.nodes = {}
        self.edges = {}
        self.add_node(root_id, root_weight, label=root_label, group="Root")

    def _cast(self, value):
        return Fraction(value) if self.use_exact else float(value)

    def add_node(self, node_id, weight, label=None, group=None):
        node = Node(node_id, self._cast(weight), label=label, group=group)
        self.nodes[node_id] = node
        return node

    def add_edge(self, edge_id, parent_id, child_id, length, x_bar):
        u = self.nodes[parent_id]
        v = self.nodes[child_id]
        edge = Edge(edge_id, u, v, self._cast(length), self._cast(x_bar))
        u.out_edges.append(edge)
        v.parent = u
        v.edge_from_parent = edge
        self.edges[edge_id] = edge
        return edge

    def compute_initial_distances(self):
        """Tính d(v, v*) và w_v * d(v, v*) cho mọi đỉnh bằng DFS lặp O(n)."""
        root = self.nodes[self.root_id]
        root.dist = self.zero
        root.wd = root.weight * root.dist

        stack = [root]
        while stack:
            u = stack.pop()
            for edge in u.out_edges:
                v = edge.head
                v.dist = u.dist + edge.length
                v.wd = v.weight * v.dist
                stack.append(v)

    def get_current_dmax(self):
        """Tính lại toàn bộ khoảng cách và trả về max_{v in V} w_v * d(v, v*)."""
        self.compute_initial_distances()
        return max(v.wd for v in self.nodes.values())

    def clone(self):
        """Tạo bản sao độc lập của cây với toàn bộ tham số ban đầu (dùng cho thử nghiệm lặp)."""
        root = self.nodes[self.root_id]
        copied = WeightedTree(
            root_id=self.root_id,
            root_weight=root.weight,
            use_exact=self.use_exact,
            root_label=root.label,
        )
        for nid, node in self.nodes.items():
            if nid != self.root_id:
                copied.add_node(nid, node.weight, label=node.label, group=node.group)
        for eid, edge in self.edges.items():
            copied.add_edge(
                eid,
                edge.tail.id,
                edge.head.id,
                edge.initial_length,
                edge.initial_x_bar,
            )
        return copied


class Reverse1CenterSolver:
    """
    Cài đặt Giải thuật 4 và Thủ tục ManipulateData(T, e) (Giải thuật 3)
    giải Bài toán 1-Center ngược trên cây có trọng số (RCTU) trong thời gian O(n^2).
    """

    def __init__(self, tree: WeightedTree, eps=1e-9):
        self.tree = tree
        self.use_exact = tree.use_exact
        self.eps = eps
        self.zero = Fraction(0) if self.use_exact else 0.0
        self.one = Fraction(1) if self.use_exact else 1.0

        # Tập hợp và biến trạng thái của giải thuật
        self.C = set()          # Tập cạnh ứng viên (Candidate edges)
        self.E = set()          # Tập cạnh tích cực (Active edges)
        self.L = self.zero      # Chặn dưới L từ tập đỉnh cố định F
        self.D_max = self.zero  # Giá trị hàm mục tiêu hiện tại
        self.B = self.zero      # Ngân sách còn lại
        self.history = []       # Nhật ký các vòng lặp

    # --- Các phép so sánh số học an toàn (hỗ trợ cả Fraction và float) ---
    def _is_close(self, a, b):
        if self.use_exact:
            return a == b
        if math.isinf(a) and math.isinf(b):
            return True
        if math.isinf(a) or math.isinf(b):
            return False
        return abs(a - b) <= self.eps

    def _is_gt(self, a, b):
        return (a > b) if self.use_exact else (a > b + self.eps)

    def _is_lt(self, a, b):
        return (a < b) if self.use_exact else (a < b - self.eps)

    # --- Các thao tác duyệt cây con O(|T_e|) bằng DFS lặp ---
    def _get_subtree_nodes(self, edge: Edge):
        """Trả về toàn bộ các đỉnh thuộc nhánh cây con T_e."""
        nodes = []
        stack = [edge.head]
        while stack:
            u = stack.pop()
            nodes.append(u)
            for out_e in u.out_edges:
                stack.append(out_e.head)
        return nodes

    def _scan_for_new_candidates(self, start_node: Node):
        """
        Duyệt từ trên xuống (top-bottom) bắt đầu từ start_node:
        - Cạnh gần gốc nhất có x_bar > 0 trở thành cạnh ứng viên mới.
        - Các đỉnh nằm phía trên (không còn cải thiện được) đưa vào tập X / F.
        """
        new_candidates = []
        fixed_nodes = []
        stack = [start_node]

        while stack:
            u = stack.pop()
            fixed_nodes.append(u)
            for edge in u.out_edges:
                if self._is_gt(edge.x_bar, self.zero):
                    new_candidates.append(edge)
                else:
                    stack.append(edge.head)

        return new_candidates, fixed_nodes

    def _find_representative_node(self, edge: Edge):
        """
        Mệnh đề 3.1 (Công thức 3.3): Tìm nút đại diện v_e có trọng số w_v nhỏ nhất
        trong số các đỉnh đạt giá trị max w_v * d(v, v*) trên nhánh T_e.
        """
        subtree = self._get_subtree_nodes(edge)
        max_wd = max(v.wd for v in subtree)

        rep = None
        for v in subtree:
            if self._is_close(v.wd, max_wd):
                if rep is None or self._is_lt(v.weight, rep.weight):
                    rep = v
        edge.rep_node = rep
        return rep

    def _compute_delta_e_and_gamma(self, edge: Edge):
        """
        Công thức (3.5) và Mệnh đề 3.3: Tính ngưỡng đổi ngôi nội bộ Delta_e
        và nút kế nhiệm Gamma(v_e) bên trong nhánh T_e.
        """
        v_e = edge.rep_node
        min_delta = math.inf
        gamma = None

        for v in self._get_subtree_nodes(edge):
            # Chỉ xét đỉnh v có 0 < w_v < w_{v_e} và d(v, v*) > d(v_e, v*)
            if (self._is_lt(v.weight, v_e.weight)
                    and self._is_gt(v.weight, self.zero)
                    and self._is_gt(v.dist, v_e.dist)):
                num = v_e.wd - v.wd
                if not self._is_gt(num, self.zero):
                    continue
                x_hat = num / (v_e.weight - v.weight)
                delta_v = v_e.weight * x_hat

                if self._is_lt(delta_v, min_delta):
                    min_delta = delta_v
                    gamma = v
                elif self._is_close(delta_v, min_delta):
                    if gamma is None or self._is_lt(v.weight, gamma.weight):
                        gamma = v

        edge.delta_e = min_delta
        edge.gamma_node = gamma

    # --------------------------------------------------------------------------
    # THỦ TỤC: ManipulateData(T, e) (Giải thuật 3)
    # --------------------------------------------------------------------------
    def manipulate_data(self, e: Edge, delta):
        """
        Cập nhật vật lý và cấu trúc cho nhánh tích cực T_e sau bước nhảy Delta:
        1. Giảm l_e, giảm x_bar_e và cập nhật khoảng cách cho mọi đỉnh trong T_e.
        2. Xử lý Trường hợp 1: Đổi nút đại diện nếu Delta_e == Delta.
        3. Xử lý Trường hợp 2: Nếu x_bar_e == 0, xóa e khỏi C, E và tìm ứng viên mới.
        """
        v_e = e.rep_node
        x_e = delta / v_e.weight

        # Cập nhật độ dài cạnh e, giới hạn rút ngắn và khoảng cách nhánh T_e
        e.length -= x_e
        e.x_bar -= x_e
        if not self.use_exact:
            if e.x_bar <= self.eps:
                e.x_bar = 0.0
            if e.length < 0.0 and abs(e.length) <= self.eps:
                e.length = 0.0

        for v in self._get_subtree_nodes(e):
            v.dist -= x_e
            v.wd = v.weight * v.dist

        # Kiểm tra Trường hợp 1: Đổi ngôi nút đại diện nội bộ nhánh
        if self._is_close(e.delta_e, delta) and e.gamma_node is not None:
            e.rep_node = e.gamma_node
            self._compute_delta_e_and_gamma(e)
        else:
            if not math.isinf(e.delta_e):
                e.delta_e -= delta

        # Kiểm tra Trường hợp 2: Cạnh e chạm giới hạn rút ngắn (x_bar_e == 0)
        if self._is_close(e.x_bar, self.zero):
            self.C.discard(e)
            self.E.discard(e)

            new_candidates, X_fixed = self._scan_for_new_candidates(e.head)

            for e_prime in new_candidates:
                self.C.add(e_prime)
                self._find_representative_node(e_prime)
                if self._is_close(e_prime.rep_node.wd, self.D_max):
                    self.E.add(e_prime)
                    self._compute_delta_e_and_gamma(e_prime)

            for v in X_fixed:
                if self._is_gt(v.wd, self.L):
                    self.L = v.wd

    # --------------------------------------------------------------------------
    # GIẢI THUẬT CHÍNH: Giải thuật 4 (Mục 3.4.2)
    # --------------------------------------------------------------------------
    def solve(self, budget, record_history=True):
        """
        Thực thi giải thuật tổ hợp O(n^2) giải Bài toán 1-Center ngược trên cây.
        Trả về: (giá trị tối ưu D_max, tổng số vòng lặp).
        """
        initial_budget = Fraction(budget) if self.use_exact else float(budget)
        self.B = initial_budget
        self.history = []

        # === PHA 1: KHỞI TẠO HỆ THỐNG ===
        self.tree.compute_initial_distances()
        root = self.tree.nodes[self.tree.root_id]

        init_cands, fixed_F = self._scan_for_new_candidates(root)
        self.C = set(init_cands)
        self.L = max((v.wd for v in fixed_F), default=self.zero)
        self.D_max = max(v.wd for v in self.tree.nodes.values())

        self.E = set()
        for e in self.C:
            self._find_representative_node(e)
            if self._is_close(e.rep_node.wd, self.D_max):
                self.E.add(e)
                self._compute_delta_e_and_gamma(e)

        # === PHA 2: VÒNG LẶP ĐIỀU PHỐI NGÂN SÁCH ===
        iterations = 0
        while (self._is_gt(self.B, self.zero)
               and self._is_gt(self.D_max, self.L)
               and len(self.E) > 0):

            # Tổng nghịch đảo trọng số W = sum_{e in E} (1 / w_{v_e}) (Công thức 3.4)
            W = sum((self.one / e.rep_node.weight for e in self.E), self.zero)

            # Mệnh đề 3.4: Ngưỡng kịch trần độ dài cạnh Delta_U
            delta_U = min(e.rep_node.weight * e.x_bar for e in self.E)

            # Mệnh đề 3.5: Ngưỡng kích hoạt nhánh mới hoặc chạm chặn dưới Delta_C
            inactive_edges = self.C - self.E
            if inactive_edges:
                max_inactive = max(e.rep_node.wd for e in inactive_edges)
                D = max(max_inactive, self.L)
            else:
                D = self.L
            delta_C = self.D_max - D

            # Mệnh đề 3.3 & Ràng buộc ngân sách
            delta_e_min = min((e.delta_e for e in self.E), default=math.inf)
            delta_B = self.B / W

            # Định lý 11 & Công thức (3.6): Xác định bước nhảy tối ưu Delta
            delta = min(delta_e_min, delta_C, delta_U, delta_B)
            if not self._is_gt(delta, self.zero):
                break

            # Trừ ngân sách và cập nhật hàm mục tiêu
            self.B -= W * delta
            if not self.use_exact and self.B <= self.eps:
                self.B = 0.0
            self.D_max -= delta

            if record_history:
                self.history.append({
                    "iter": iterations,
                    "E": sorted([e.id for e in self.E]),
                    "A": sorted([e.rep_node.id for e in self.E]),
                    "W": W,
                    "delta": delta,
                    "B": self.B,
                    "budget_spent": initial_budget - self.B,
                    "L": self.L,
                    "D_max": self.D_max,
                })

            # === PHA 3: CẬP NHẬT CẤU TRÚC NHÁNH CON (ManipulateData) ===
            for e in list(self.E):
                self.manipulate_data(e, delta)

            # Kiểm tra Trường hợp 3: Kết nạp các nhánh không tích cực vừa đạt D_max
            if self._is_close(delta, delta_C):
                for e in list(self.C - self.E):
                    if self._is_close(e.rep_node.wd, self.D_max):
                        self.E.add(e)
                        self._compute_delta_e_and_gamma(e)

            iterations += 1

        return self.D_max, iterations