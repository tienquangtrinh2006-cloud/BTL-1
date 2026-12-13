"""
Module bieu dien trang thai bai toan 8-puzzle va cac phep toan chuyen trang thai.
Bang 3x3 duoc bieu dien bang tuple 9 phan tu (tu 0 den 8), trong do 0 la o trong.
"""

import random
from typing import List, Tuple

# trang thai dich chuan cua bai toan 8-puzzle (0 la o trong o goc duoi ben phai)
GOAL_STATE: Tuple[int, ...] = (1, 2, 3, 4, 5, 6, 7, 8, 0)

# kich thuoc bang 3x3
BOARD_SIZE = 3

# dinh nghia 4 huong di chuyen hop le cua o trong (dong, cot)
MOVES = {
    "UP": (-1, 0),
    "DOWN": (1, 0),
    "LEFT": (0, -1),
    "RIGHT": (0, 1),
}

# anh xa huong di chuyen nguoc lai (dung khi sinh test ngau nhien de tranh di lui)
OPPOSITE_MOVE = {
    "UP": "DOWN",
    "DOWN": "UP",
    "LEFT": "RIGHT",
    "RIGHT": "LEFT",
}


def is_valid_state(state: Tuple[int, ...]) -> bool:
    """
    Kiem tra trang thai co hop le hay khong.
    Trang thai hop le phai co dung 9 phan tu la hoan vi cua cac so tu 0 den 8.
    """
    return len(state) == 9 and set(state) == set(range(9))


def count_inversions(state: Tuple[int, ...]) -> int:
    """
    Dem so cap nghich the trong bang (bo qua o trong 0).
    Cap nghich the la cap (a, b) ma a dung truoc b nhung a > b.
    """
    tiles = [x for x in state if x != 0]
    inversions = 0
    for i in range(len(tiles)):
        for j in range(i + 1, len(tiles)):
            if tiles[i] > tiles[j]:
                inversions += 1
    return inversions


def is_solvable(state: Tuple[int, ...], goal: Tuple[int, ...] = GOAL_STATE) -> bool:
    """
    Kiem tra xem tu trang thai ban dau co the di toi trang thai dich hay khong.
    Voi bang 3x3 (chieu rong le), hai trang thai co the chuyen doi qua lai
    khi va chi khi so nghich the cua chung cung tinh chan le.
    """
    if not is_valid_state(state) or not is_valid_state(goal):
        return False
    return (count_inversions(state) % 2) == (count_inversions(goal) % 2)


def get_neighbors(state: Tuple[int, ...]) -> List[Tuple[str, Tuple[int, ...]]]:
    """
    Sinh ra tat ca cac trang thai ke hop le tu trang thai hien tai.
    Moi phan tu tra ve gom: (ten_phep_toan, trang_thai_moi).
    Phep toan tinh theo huong di chuyen cua o trong (0).
    """
    # tim vi tri o trong (so 0) trong mang 1 chieu
    blank_idx = state.index(0)
    row, col = divmod(blank_idx, BOARD_SIZE)

    neighbors: List[Tuple[str, Tuple[int, ...]]] = []

    for move_name, (dr, dc) in MOVES.items():
        new_row = row + dr
        new_col = col + dc

        # kiem tra vi tri moi co nam trong pham vi bang 3x3 khong
        if 0 <= new_row < BOARD_SIZE and 0 <= new_col < BOARD_SIZE:
            new_idx = new_row * BOARD_SIZE + new_col

            # doi cho o trong voi o ke ben de tao trang thai moi
            new_state_list = list(state)
            new_state_list[blank_idx], new_state_list[new_idx] = (
                new_state_list[new_idx],
                new_state_list[blank_idx],
            )
            neighbors.append((move_name, tuple(new_state_list)))

    return neighbors


def generate_random_state(steps: int = 25, seed: int = None) -> Tuple[int, ...]:
    """
    Sinh ngau nhien mot trang thai giai duoc bang cach di chuyen nguoc tu trang thai dich.
    Cach nay dam bao 100% trang thai sinh ra luon giai duoc.
    """
    rng = random.Random(seed)
    current = GOAL_STATE
    last_move = None

    for _ in range(steps):
        neighbors = get_neighbors(current)
        # han che quay lai ngay trang thai vua di qua cho do trung
        if last_move is not None:
            filtered = [
                (m, s) for m, s in neighbors if m != OPPOSITE_MOVE[last_move]
            ]
            if filtered:
                neighbors = filtered
        move, current = rng.choice(neighbors)
        last_move = move

    return current


def state_to_matrix(state: Tuple[int, ...]) -> List[List[int]]:
    """Chuyen tuple 9 phan tu sang ma tran 3x3."""
    return [list(state[i : i + BOARD_SIZE]) for i in range(0, 9, BOARD_SIZE)]


def matrix_to_state(matrix: List[List[int]]) -> Tuple[int, ...]:
    """Chuyen ma tran 3x3 sang tuple 9 phan tu."""
    return tuple(cell for row in matrix for cell in row)


def format_board(state: Tuple[int, ...]) -> str:
    """In bang 3x3 ra chuoi ky tu dep de xem tren terminal."""
    lines = ["+---+---+---+"]
    for r in range(BOARD_SIZE):
        row_vals = state[r * BOARD_SIZE : (r + 1) * BOARD_SIZE]
        row_str = "| " + " | ".join(" " if v == 0 else str(v) for v in row_vals) + " |"
        lines.append(row_str)
        lines.append("+---+---+---+")
    return "\n".join(lines)
