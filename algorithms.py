"""
Module cai dat cac thuat toan tim kiem trong khong gian trang thai cho 8-puzzle:
- BFS (Breadth-First Search): tim kiem theo chieu rong
- DFS (Depth-First Search): tim kiem theo chieu sau (co gioi han do sau)
- A* (A-Star): tim kiem co thong tin dung heuristic Misplaced va Manhattan
"""

from collections import deque
from dataclasses import dataclass, field
import heapq
import time
from typing import Callable, Dict, List, Optional, Tuple

from heuristics import h_manhattan, h_misplaced
from puzzle import GOAL_STATE, get_neighbors, is_solvable


@dataclass
class SearchResult:
    """Luu tru ket qua sau khi chay mot thuat toan tim kiem."""

    algorithm: str
    found: bool
    path: List[str] = field(default_factory=list)
    states: List[Tuple[int, ...]] = field(default_factory=list)
    steps: int = 0
    expanded: int = 0
    generated: int = 0
    max_frontier: int = 0
    time_ms: float = 0.0
    note: str = ""


def reconstruct_path(
    parent: Dict[Tuple[int, ...], Tuple[Optional[Tuple[int, ...]], Optional[str]]],
    goal_state: Tuple[int, ...],
) -> Tuple[List[str], List[Tuple[int, ...]]]:
    """
    Truy vet nguoc tu trang thai dich ve trang thai ban dau
    de lay danh sach cac nuoc di va danh sach cac trang thai.
    """
    moves: List[str] = []
    states: List[Tuple[int, ...]] = []
    cur: Optional[Tuple[int, ...]] = goal_state

    while cur is not None:
        states.append(cur)
        prev_state, move = parent[cur]
        if move is not None:
            moves.append(move)
        cur = prev_state

    moves.reverse()
    states.reverse()
    return moves, states


def bfs(
    start: Tuple[int, ...],
    goal: Tuple[int, ...] = GOAL_STATE,
    max_expanded: int = 200000,
) -> SearchResult:
    """
    Thuat toan tim kiem theo chieu rong (BFS).
    Su dung hang doi (queue) de mo rong theo tung muc do sau.
    Dam bao tim duoc loi giai ngan nhat nhung ton bo nho khi loi giai sau.
    """
    t0 = time.perf_counter()

    # kiem tra nhanh xem trang thai co giai duoc khong
    if not is_solvable(start, goal):
        return SearchResult(
            algorithm="BFS",
            found=False,
            time_ms=(time.perf_counter() - t0) * 1000,
            note="Trang thai khong giai duoc",
        )

    if start == goal:
        return SearchResult(
            algorithm="BFS",
            found=True,
            path=[],
            states=[start],
            steps=0,
            expanded=0,
            generated=1,
            max_frontier=1,
            time_ms=(time.perf_counter() - t0) * 1000,
        )

    queue = deque([start])
    # parent vua dung de truy vet duong di, vua dung lam tap visited
    parent: Dict[Tuple[int, ...], Tuple[Optional[Tuple[int, ...]], Optional[str]]] = {
        start: (None, None)
    }

    expanded = 0
    generated = 1
    max_frontier = 1

    while queue:
        if len(queue) > max_frontier:
            max_frontier = len(queue)

        current = queue.popleft()
        expanded += 1

        # neu vuot qua nguong mo rong thi dung de tranh tran RAM
        if expanded > max_expanded:
            return SearchResult(
                algorithm="BFS",
                found=False,
                expanded=expanded,
                generated=generated,
                max_frontier=max_frontier,
                time_ms=(time.perf_counter() - t0) * 1000,
                note=f"Vuot gioi han {max_expanded} trang thai mo rong",
            )

        for move, neighbor in get_neighbors(current):
            if neighbor not in parent:
                parent[neighbor] = (current, move)
                generated += 1

                # kiem tra dich ngay khi sinh ra de giam thoi gian chay
                if neighbor == goal:
                    moves, states = reconstruct_path(parent, goal)
                    return SearchResult(
                        algorithm="BFS",
                        found=True,
                        path=moves,
                        states=states,
                        steps=len(moves),
                        expanded=expanded,
                        generated=generated,
                        max_frontier=max(max_frontier, len(queue)),
                        time_ms=(time.perf_counter() - t0) * 1000,
                    )

                queue.append(neighbor)

    return SearchResult(
        algorithm="BFS",
        found=False,
        expanded=expanded,
        generated=generated,
        max_frontier=max_frontier,
        time_ms=(time.perf_counter() - t0) * 1000,
        note="Khong tim thay loi giai",
    )


def dfs(
    start: Tuple[int, ...],
    goal: Tuple[int, ...] = GOAL_STATE,
    max_depth: int = 35,
    max_expanded: int = 200000,
) -> SearchResult:
    """
    Thuat toan tim kiem theo chieu sau (DFS) co gioi han do sau max_depth.
    Su dung ngan xep (stack). Khong dam bao tim ra duong di ngan nhat va
    co the khong tim thay dich neu loi giai nam sau hon max_depth hoac bi cat nhanh.
    """
    t0 = time.perf_counter()

    if not is_solvable(start, goal):
        return SearchResult(
            algorithm="DFS",
            found=False,
            time_ms=(time.perf_counter() - t0) * 1000,
            note="Trang thai khong giai duoc",
        )

    if start == goal:
        return SearchResult(
            algorithm="DFS",
            found=True,
            path=[],
            states=[start],
            steps=0,
            expanded=0,
            generated=1,
            max_frontier=1,
            time_ms=(time.perf_counter() - t0) * 1000,
        )

    # moi phan tu trong stack gom: (trang_thai, do_sau, danh_sach_nuoc_di, danh_sach_trang_thai)
    # dung best_depth de luu do sau nho nhat da tham mot trang thai, tranh lap vo han
    stack: List[Tuple[Tuple[int, ...], int, List[str], List[Tuple[int, ...]]]] = [
        (start, 0, [], [start])
    ]
    best_depth: Dict[Tuple[int, ...], int] = {start: 0}

    expanded = 0
    generated = 1
    max_frontier = 1

    while stack:
        if len(stack) > max_frontier:
            max_frontier = len(stack)

        current, depth, path, states = stack.pop()

        if current == goal:
            return SearchResult(
                algorithm="DFS",
                found=True,
                path=path,
                states=states,
                steps=len(path),
                expanded=expanded,
                generated=generated,
                max_frontier=max_frontier,
                time_ms=(time.perf_counter() - t0) * 1000,
                note=f"Gioi han do sau = {max_depth}",
            )

        if depth >= max_depth:
            continue

        expanded += 1
        if expanded > max_expanded:
            return SearchResult(
                algorithm="DFS",
                found=False,
                expanded=expanded,
                generated=generated,
                max_frontier=max_frontier,
                time_ms=(time.perf_counter() - t0) * 1000,
                note=f"Vuot gioi han {max_expanded} trang thai (max_depth={max_depth})",
            )

        # dao nguoc thu tu neighbor de khi pop tu stack se duyet theo thu tu UP, DOWN, LEFT, RIGHT
        neighbors = get_neighbors(current)
        for move, neighbor in reversed(neighbors):
            next_depth = depth + 1
            # chi tham lai neu chua tung tham hoac tim duoc duong ngan hon den trang thai do
            if neighbor not in best_depth or next_depth < best_depth[neighbor]:
                best_depth[neighbor] = next_depth
                generated += 1
                stack.append(
                    (neighbor, next_depth, path + [move], states + [neighbor])
                )

    return SearchResult(
        algorithm="DFS",
        found=False,
        expanded=expanded,
        generated=generated,
        max_frontier=max_frontier,
        time_ms=(time.perf_counter() - t0) * 1000,
        note=f"Khong tim thay trong gioi han do sau {max_depth}",
    )


def astar(
    start: Tuple[int, ...],
    heuristic_fn: Callable[[Tuple[int, ...], Tuple[int, ...]], int],
    algorithm_name: str = "A*",
    goal: Tuple[int, ...] = GOAL_STATE,
    max_expanded: int = 200000,
) -> SearchResult:
    """
    Thuat toan tim kiem A* voi ham danh gia f(n) = g(n) + h(n).
    - g(n): chi phi tu trang thai dau den trang thai hien tai (so buoc da di)
    - h(n): uoc luong chi phi tu trang thai hien tai den dich (heuristic)
    Vi ca Misplaced va Manhattan deu la heuristic admissible nen A* luon tim duoc loi giai toi uu.
    """
    t0 = time.perf_counter()

    if not is_solvable(start, goal):
        return SearchResult(
            algorithm=algorithm_name,
            found=False,
            time_ms=(time.perf_counter() - t0) * 1000,
            note="Trang thai khong giai duoc",
        )

    if start == goal:
        return SearchResult(
            algorithm=algorithm_name,
            found=True,
            path=[],
            states=[start],
            steps=0,
            expanded=0,
            generated=1,
            max_frontier=1,
            time_ms=(time.perf_counter() - t0) * 1000,
        )

    # hang doi uu tien luu tuple: (f, h, tie_breaker, trang_thai)
    # tie_breaker giup tranh so sanh truc tiep tuple trang thai khi f va h bang nhau
    h0 = heuristic_fn(start, goal)
    counter = 0
    open_heap: List[Tuple[int, int, int, Tuple[int, ...]]] = [(h0, h0, counter, start)]

    # luu gia tri g tot nhat da biet cho moi trang thai
    g_score: Dict[Tuple[int, ...], int] = {start: 0}
    parent: Dict[Tuple[int, ...], Tuple[Optional[Tuple[int, ...]], Optional[str]]] = {
        start: (None, None)
    }
    closed_set = set()

    expanded = 0
    generated = 1
    max_frontier = 1

    while open_heap:
        if len(open_heap) > max_frontier:
            max_frontier = len(open_heap)

        _, _, _, current = heapq.heappop(open_heap)

        # bo qua neu trang thai nay da duoc mo rong voi chi phi tot hon truoc do
        if current in closed_set:
            continue

        if current == goal:
            moves, states = reconstruct_path(parent, goal)
            return SearchResult(
                algorithm=algorithm_name,
                found=True,
                path=moves,
                states=states,
                steps=len(moves),
                expanded=expanded,
                generated=generated,
                max_frontier=max_frontier,
                time_ms=(time.perf_counter() - t0) * 1000,
            )

        closed_set.add(current)
        expanded += 1

        if expanded > max_expanded:
            return SearchResult(
                algorithm=algorithm_name,
                found=False,
                expanded=expanded,
                generated=generated,
                max_frontier=max_frontier,
                time_ms=(time.perf_counter() - t0) * 1000,
                note=f"Vuot gioi han {max_expanded} trang thai mo rong",
            )

        cur_g = g_score[current]

        for move, neighbor in get_neighbors(current):
            if neighbor in closed_set:
                continue

            tentative_g = cur_g + 1
            # cap nhat neu tim thay duong di ngan hon den neighbor
            if neighbor not in g_score or tentative_g < g_score[neighbor]:
                g_score[neighbor] = tentative_g
                parent[neighbor] = (current, move)
                h_val = heuristic_fn(neighbor, goal)
                f_val = tentative_g + h_val
                counter += 1
                generated += 1
                heapq.heappush(open_heap, (f_val, h_val, counter, neighbor))

    return SearchResult(
        algorithm=algorithm_name,
        found=False,
        expanded=expanded,
        generated=generated,
        max_frontier=max_frontier,
        time_ms=(time.perf_counter() - t0) * 1000,
        note="Khong tim thay loi giai",
    )


def solve(
    algorithm_key: str,
    start: Tuple[int, ...],
    goal: Tuple[int, ...] = GOAL_STATE,
    dfs_max_depth: int = 35,
    max_expanded: int = 200000,
) -> SearchResult:
    """
    Ham tien ich goi nhanh thuat toan theo ten.
    Ho tro: 'BFS', 'DFS', 'A* (Misplaced)', 'A* (Manhattan)'.
    """
    if algorithm_key == "BFS":
        return bfs(start, goal=goal, max_expanded=max_expanded)
    if algorithm_key == "DFS":
        return dfs(
            start, goal=goal, max_depth=dfs_max_depth, max_expanded=max_expanded
        )
    if algorithm_key == "A* (Misplaced)":
        return astar(
            start,
            heuristic_fn=h_misplaced,
            algorithm_name="A* (Misplaced)",
            goal=goal,
            max_expanded=max_expanded,
        )
    if algorithm_key == "A* (Manhattan)":
        return astar(
            start,
            heuristic_fn=h_manhattan,
            algorithm_name="A* (Manhattan)",
            goal=goal,
            max_expanded=max_expanded,
        )
    raise ValueError(f"Thuat toan khong ho tro: {algorithm_key}")


ALGORITHM_LIST = ["BFS", "DFS", "A* (Misplaced)", "A* (Manhattan)"]
