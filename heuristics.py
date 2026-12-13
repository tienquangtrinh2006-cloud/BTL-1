"""
Module chua cac ham heuristic cho thuat toan A* trong bai toan 8-puzzle.
Gom 2 ham chinh:
1. So o sai vi tri (Misplaced Tiles / Hamming distance)
2. Khoang cach Manhattan (Manhattan distance)
"""

from typing import Callable, Dict, Tuple
from puzzle import BOARD_SIZE, GOAL_STATE


def h_misplaced(state: Tuple[int, ...], goal: Tuple[int, ...] = GOAL_STATE) -> int:
    """
    Ham heuristic 1: Dem so o sai vi tri so voi trang thai dich.
    Khong tinh o trong (0) de dam bao tinh chap nhan duoc (admissible).
    """
    count = 0
    for idx, value in enumerate(state):
        if value != 0 and value != goal[idx]:
            count += 1
    return count


def h_manhattan(state: Tuple[int, ...], goal: Tuple[int, ...] = GOAL_STATE) -> int:
    """
    Ham heuristic 2: Tong khoang cach Manhattan cua tung o den vi tri dich cua no.
    Cong thuc cho moi o: |row_hien_tai - row_dich| + |col_hien_tai - col_dich|.
    Khong tinh o trong (0). Ham nay chat hon h_misplaced va van dam bao admissible.
    """
    # luu lai vi tri dich cua tung gia tri de tra cuu nhanh
    goal_pos = {val: divmod(idx, BOARD_SIZE) for idx, val in enumerate(goal)}

    total_distance = 0
    for idx, value in enumerate(state):
        if value == 0:
            continue
        cur_row, cur_col = divmod(idx, BOARD_SIZE)
        goal_row, goal_col = goal_pos[value]
        total_distance += abs(cur_row - goal_row) + abs(cur_col - goal_col)

    return total_distance


# danh sach cac ham heuristic de tien chon trong code va giao dien
HEURISTICS: Dict[str, Callable[[Tuple[int, ...], Tuple[int, ...]], int]] = {
    "Misplaced": h_misplaced,
    "Manhattan": h_manhattan,
}
