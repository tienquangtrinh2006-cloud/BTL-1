"""
Giao dien do hoa (Tkinter) hien thi qua trinh di chuyen cac o cua bai toan 8-puzzle.
Ho tro:
- Chon bo test co san, sinh ngau nhien hoac nhap tay trang thai 3x3
- Chon thuat toan: BFS, DFS, A* (Misplaced), A* (Manhattan)
- Chay animation tung buoc (Play/Pause, Buoc truoc, Buoc sau, Dat lai, chinh toc do)
- So sanh nhanh tat ca cac thuat toan tren cung mot trang thai hien tai
"""

import json
import os
import tkinter as tk
from tkinter import messagebox, ttk
from typing import List, Optional, Tuple

from algorithms import ALGORITHM_LIST, SearchResult, solve
from heuristics import h_manhattan, h_misplaced
from puzzle import (
    BOARD_SIZE,
    GOAL_STATE,
    generate_random_state,
    is_solvable,
    is_valid_state,
)


class EightPuzzleGUI:
    """Lop quan ly toan bo giao dien giai 8-puzzle."""

    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("Giai bai toan 8-Puzzle - BFS, DFS, A*")
        self.root.geometry("940x640")
        self.root.minsize(880, 600)
        self.root.configure(bg="#F4F6F9")

        # tai danh sach test case tu file json
        self.test_cases = self._load_test_cases()

        # trang thai ban dau mac dinh (lay tu test case dau tien neu co)
        self.start_state: Tuple[int, ...] = (
            tuple(self.test_cases[0]["state"])
            if self.test_cases
            else (1, 5, 2, 4, 0, 3, 7, 8, 6)
        )
        self.current_state: Tuple[int, ...] = self.start_state

        # bien luu ket qua giai va trang thai animation
        self.result: Optional[SearchResult] = None
        self.step_index: int = 0
        self.is_playing: bool = False
        self.after_id: Optional[str] = None

        # xay dung cac thanh phan giao dien
        self._build_ui()
        self._render_board(self.current_state)
        self._update_heuristic_preview()

    def _load_test_cases(self) -> List[dict]:
        """Doc danh sach test case tu thu muc data/test_cases.json."""
        base_dir = os.path.dirname(os.path.abspath(__file__))
        path = os.path.join(base_dir, "data", "test_cases.json")
        if not os.path.exists(path):
            return []
        try:
            with open(path, "r", encoding="utf-8") as f:
                data = json.load(f)
            cases = list(data.get("test_cases", []))
            if "unsolvable_case" in data:
                cases.append(data["unsolvable_case"])
            return cases
        except Exception:
            return []

    def _build_ui(self):
        """Tao bo cuc chinh gom 2 cot: ben trai la bang 3x3, ben phai la bang dieu khien."""
        # thanh tieu de
        header = tk.Frame(self.root, bg="#1E3A5F", height=54)
        header.pack(fill=tk.X)
        header.pack_propagate(False)

        tk.Label(
            header,
            text="CHUONG TRINH GIAI BAI TOAN 8-PUZZLE",
            font=("Segoe UI", 15, "bold"),
            fg="white",
            bg="#1E3A5F",
        ).pack(side=tk.LEFT, padx=18, pady=10)

        tk.Label(
            header,
            text="BFS  |  DFS  |  A* (Misplaced & Manhattan)",
            font=("Segoe UI", 10),
            fg="#CBD5E1",
            bg="#1E3A5F",
        ).pack(side=tk.RIGHT, padx=18)

        # khung noi dung chinh
        main_frame = tk.Frame(self.root, bg="#F4F6F9")
        main_frame.pack(fill=tk.BOTH, expand=True, padx=16, pady=14)

        # === COT TRAI: BANG 3x3 VA NUT DIEU KHIEN ANIMATION ===
        left_frame = tk.Frame(main_frame, bg="#F4F6F9")
        left_frame.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 16))

        board_card = tk.Frame(
            left_frame, bg="white", bd=1, relief=tk.SOLID, padx=16, pady=16
        )
        board_card.pack()

        self.step_label = tk.Label(
            board_card,
            text="Buoc: 0 / 0",
            font=("Segoe UI", 12, "bold"),
            bg="white",
            fg="#1E293B",
        )
        self.step_label.pack(pady=(0, 8))

        # luoi 3x3 hien thi cac o so
        grid_frame = tk.Frame(board_card, bg="#334155", padx=6, pady=6)
        grid_frame.pack()

        self.tiles: List[tk.Label] = []
        for idx in range(9):
            r, c = divmod(idx, BOARD_SIZE)
            lbl = tk.Label(
                grid_frame,
                text="",
                width=4,
                height=2,
                font=("Segoe UI", 26, "bold"),
                relief=tk.RAISED,
                bd=2,
            )
            lbl.grid(row=r, column=c, padx=4, pady=4)
            self.tiles.append(lbl)

        self.move_info_label = tk.Label(
            board_card,
            text="Trang thai ban dau",
            font=("Segoe UI", 10),
            bg="white",
            fg="#475569",
        )
        self.move_info_label.pack(pady=(10, 4))

        # hien thi gia tri heuristic hien tai cua bang
        self.heuristic_label = tk.Label(
            board_card,
            text="",
            font=("Segoe UI", 9),
            bg="white",
            fg="#0F766E",
        )
        self.heuristic_label.pack(pady=(0, 10))

        # hang nut dieu khien animation
        anim_frame = tk.Frame(board_card, bg="white")
        anim_frame.pack(pady=(4, 6))

        self.btn_reset = ttk.Button(anim_frame, text="|< Dat lai", width=10, command=self.reset_animation)
        self.btn_reset.grid(row=0, column=0, padx=3)

        self.btn_prev = ttk.Button(anim_frame, text="< Truoc", width=9, command=self.prev_step)
        self.btn_prev.grid(row=0, column=1, padx=3)

        self.btn_play = ttk.Button(anim_frame, text="Chay", width=9, command=self.toggle_play)
        self.btn_play.grid(row=0, column=2, padx=3)

        self.btn_next = ttk.Button(anim_frame, text="Sau >", width=9, command=self.next_step)
        self.btn_next.grid(row=0, column=3, padx=3)

        # thanh truot chinh toc do di chuyen (ms moi buoc)
        speed_frame = tk.Frame(board_card, bg="white")
        speed_frame.pack(fill=tk.X, pady=(6, 0))

        tk.Label(
            speed_frame, text="Toc do (ms/buoc):", font=("Segoe UI", 9), bg="white"
        ).pack(side=tk.LEFT)

        self.speed_var = tk.IntVar(value=450)
        speed_scale = ttk.Scale(
            speed_frame,
            from_=100,
            to=1200,
            orient=tk.HORIZONTAL,
            variable=self.speed_var,
        )
        speed_scale.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=8)

        # === COT PHAI: CAU HINH, KET QUA VA SO SANH ===
        right_frame = tk.Frame(main_frame, bg="#F4F6F9")
        right_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        # khung chon trang thai dau vao
        input_card = tk.LabelFrame(
            right_frame,
            text="1. Chon trang thai ban dau",
            font=("Segoe UI", 10, "bold"),
            bg="white",
            fg="#1E293B",
            padx=12,
            pady=10,
        )
        input_card.pack(fill=tk.X, pady=(0, 10))

        # dropdown chon test case co san
        tc_row = tk.Frame(input_card, bg="white")
        tc_row.pack(fill=tk.X, pady=(0, 6))

        tk.Label(tc_row, text="Bo test:", bg="white", font=("Segoe UI", 9)).pack(side=tk.LEFT)
        self.tc_var = tk.StringVar()
        tc_names = [f"{tc['id']} - {tc['name']}" for tc in self.test_cases]
        self.tc_combo = ttk.Combobox(
            tc_row, textvariable=self.tc_var, values=tc_names, state="readonly", width=34
        )
        if tc_names:
            self.tc_combo.current(0)
        self.tc_combo.pack(side=tk.LEFT, padx=8, fill=tk.X, expand=True)
        self.tc_combo.bind("<<ComboboxSelected>>", self.on_select_testcase)

        ttk.Button(tc_row, text="Ngau nhien", command=self.on_random_state).pack(side=tk.LEFT)

        # o nhap tay 9 so
        manual_row = tk.Frame(input_card, bg="white")
        manual_row.pack(fill=tk.X)

        tk.Label(
            manual_row, text="Nhap tay (9 so, 0=trong):", bg="white", font=("Segoe UI", 9)
        ).pack(side=tk.LEFT)
        self.manual_entry = ttk.Entry(manual_row)
        self.manual_entry.insert(0, " ".join(str(x) for x in self.start_state))
        self.manual_entry.pack(side=tk.LEFT, padx=8, fill=tk.X, expand=True)
        ttk.Button(manual_row, text="Ap dung", command=self.on_apply_manual).pack(side=tk.LEFT)

        # khung chon thuat toan va nut chay
        algo_card = tk.LabelFrame(
            right_frame,
            text="2. Chon thuat toan & Giai",
            font=("Segoe UI", 10, "bold"),
            bg="white",
            fg="#1E293B",
            padx=12,
            pady=10,
        )
        algo_card.pack(fill=tk.X, pady=(0, 10))

        algo_row = tk.Frame(algo_card, bg="white")
        algo_row.pack(fill=tk.X)

        tk.Label(algo_row, text="Thuat toan:", bg="white", font=("Segoe UI", 9)).pack(side=tk.LEFT)
        self.algo_var = tk.StringVar(value="A* (Manhattan)")
        self.algo_combo = ttk.Combobox(
            algo_row,
            textvariable=self.algo_var,
            values=ALGORITHM_LIST,
            state="readonly",
            width=20,
        )
        self.algo_combo.pack(side=tk.LEFT, padx=8)

        ttk.Button(algo_row, text="Giai ngay", command=self.on_solve).pack(side=tk.LEFT, padx=4)
        ttk.Button(
            algo_row, text="So sanh ca 4 thuat toan", command=self.on_compare_all
        ).pack(side=tk.LEFT, padx=4)

        # khung hien thi thong so ket qua
        stats_card = tk.LabelFrame(
            right_frame,
            text="3. Thong so ket qua & Chuoi nuoc di",
            font=("Segoe UI", 10, "bold"),
            bg="white",
            fg="#1E293B",
            padx=12,
            pady=10,
        )
        stats_card.pack(fill=tk.BOTH, expand=True)

        self.result_text = tk.Text(
            stats_card,
            height=14,
            font=("Consolas", 10),
            bg="#F8FAFC",
            fg="#0F172A",
            wrap=tk.WORD,
            relief=tk.FLAT,
            padx=8,
            pady=8,
        )
        self.result_text.pack(fill=tk.BOTH, expand=True)
        self._set_result_text(
            "Chon trang thai va bam 'Giai ngay' hoac 'So sanh ca 4 thuat toan'."
        )

    def _set_result_text(self, content: str):
        """Cap nhat noi dung o text ket qua."""
        self.result_text.config(state=tk.NORMAL)
        self.result_text.delete("1.0", tk.END)
        self.result_text.insert(tk.END, content)
        self.result_text.config(state=tk.DISABLED)

    def _render_board(
        self, state: Tuple[int, ...], prev_state: Optional[Tuple[int, ...]] = None
    ):
        """Ve lai bang 3x3 va to mau o vua di chuyen (neu co)."""
        moved_tile_val = None
        if prev_state is not None and prev_state != state:
            # o vua di chuyen chinh la o dang nam tai vi tri cu cua o trong (0)
            old_blank_idx = prev_state.index(0)
            moved_tile_val = state[old_blank_idx]

        for idx, val in enumerate(state):
            lbl = self.tiles[idx]
            if val == 0:
                lbl.config(text="", bg="#E2E8F0", fg="#E2E8F0", relief=tk.SUNKEN)
            elif val == moved_tile_val:
                # highlight o vua di chuyen bang mau vang nhat
                lbl.config(text=str(val), bg="#FEF08A", fg="#854D0E", relief=tk.RAISED)
            elif val == GOAL_STATE[idx]:
                # o dang dung dung vi tri dich to mau xanh la nhe
                lbl.config(text=str(val), bg="#DCFCE7", fg="#166534", relief=tk.RAISED)
            else:
                lbl.config(text=str(val), bg="#DBEAFE", fg="#1E3A8A", relief=tk.RAISED)

    def _update_heuristic_preview(self):
        """Cap nhat thong tin heuristic va tinh giai duoc cho trang thai hien tai."""
        solvable_txt = "Giai duoc" if is_solvable(self.current_state) else "KHONG giai duoc"
        hm = h_misplaced(self.current_state)
        hman = h_manhattan(self.current_state)
        self.heuristic_label.config(
            text=f"Tinh trang: {solvable_txt} | Misplaced = {hm} | Manhattan = {hman}"
        )

    def _stop_animation(self):
        """Dung animation neu dang chay."""
        self.is_playing = False
        self.btn_play.config(text="Chay")
        if self.after_id is not None:
            self.root.after_cancel(self.after_id)
            self.after_id = None

    def _set_new_start_state(self, state: Tuple[int, ...]):
        """Dat trang thai bat dau moi va reset ket qua cu."""
        self._stop_animation()
        self.start_state = state
        self.current_state = state
        self.result = None
        self.step_index = 0
        self.manual_entry.delete(0, tk.END)
        self.manual_entry.insert(0, " ".join(str(x) for x in state))
        self.step_label.config(text="Buoc: 0 / 0")
        self.move_info_label.config(text="Trang thai ban dau")
        self._render_board(state)
        self._update_heuristic_preview()

    def on_select_testcase(self, _event=None):
        """Xu ly khi nguoi dung chon mot bo test trong dropdown."""
        idx = self.tc_combo.current()
        if 0 <= idx < len(self.test_cases):
            state = tuple(self.test_cases[idx]["state"])
            self._set_new_start_state(state)

    def on_random_state(self):
        """Sinh mot trang thai ngau nhien giai duoc."""
        state = generate_random_state(steps=18)
        self._set_new_start_state(state)

    def on_apply_manual(self):
        """Doc chuoi 9 so nguoi dung nhap tay va kiem tra hop le."""
        raw = self.manual_entry.get().replace(",", " ").split()
        try:
            nums = tuple(int(x) for x in raw)
        except ValueError:
            messagebox.showerror("Loi nhap lieu", "Vui long nhap dung 9 so nguyen tu 0 den 8.")
            return

        if not is_valid_state(nums):
            messagebox.showerror(
                "Trang thai khong hop le",
                "Trang thai phai gom du 9 so khong trung nhau tu 0 den 8 (0 la o trong).",
            )
            return

        self._set_new_start_state(nums)

    def on_solve(self):
        """Chay thuat toan da chon tren trang thai hien tai."""
        self._stop_animation()
        algo = self.algo_var.get()

        if not is_solvable(self.start_state):
            self._set_result_text(
                f"Trang thai {self.start_state} KHONG giai duoc (so nghich the le)!\n"
                "Vui long chon trang thai khac."
            )
            messagebox.showwarning(
                "Khong giai duoc",
                "Trang thai nay co so nghich the le nen khong the dua ve trang thai dich.",
            )
            return

        res = solve(algo, self.start_state)
        self.result = res
        self.step_index = 0
        self.current_state = self.start_state
        self._render_board(self.current_state)
        self._update_heuristic_preview()

        if not res.found:
            self.step_label.config(text="Buoc: 0 / 0")
            self._set_result_text(
                f"Thuat toan: {res.algorithm}\n"
                f"Ket qua: KHONG TIM THAY LOI GIAI\n"
                f"Ghi chu: {res.note}\n"
                f"So trang thai mo rong: {res.expanded}\n"
                f"Thoi gian: {res.time_ms:.2f} ms"
            )
            return

        self.step_label.config(text=f"Buoc: 0 / {res.steps}")
        self.move_info_label.config(text="San sang - bam 'Chay' hoac 'Sau >' de xem")
        moves_str = " -> ".join(res.path) if res.path else "(Da o trang thai dich)"
        summary = (
            f"Thuat toan           : {res.algorithm}\n"
            f"Do dai loi giai      : {res.steps} buoc\n"
            f"Trang thai mo rong   : {res.expanded}\n"
            f"Trang thai sinh ra   : {res.generated}\n"
            f"Tap bien lon nhat    : {res.max_frontier}\n"
            f"Thoi gian thuc hien  : {res.time_ms:.2f} ms\n"
            f"{'-' * 48}\n"
            f"Chuoi nuoc di:\n{moves_str}"
        )
        self._set_result_text(summary)

    def on_compare_all(self):
        """Chay ca 4 thuat toan tren trang thai hien tai va in bang so sanh."""
        self._stop_animation()

        if not is_solvable(self.start_state):
            messagebox.showwarning(
                "Khong giai duoc",
                "Trang thai hien tai khong giai duoc (so nghich the le).",
            )
            return

        lines = [
            f"SO SANH TREN TRANG THAI: {self.start_state}",
            "-" * 66,
            f"{'Thuat toan':<16} | {'Tim thay':<8} | {'Buoc':>5} | {'Mo rong':>8} | {'Thoi gian(ms)':>13}",
            "-" * 66,
        ]

        best_res: Optional[SearchResult] = None
        for algo in ALGORITHM_LIST:
            res = solve(algo, self.start_state)
            found_txt = "Co" if res.found else "Khong"
            steps_txt = str(res.steps) if res.found else "-"
            lines.append(
                f"{algo:<16} | {found_txt:<8} | {steps_txt:>5} | {res.expanded:>8} | {res.time_ms:>13.2f}"
            )
            if algo == "A* (Manhattan)" and res.found:
                best_res = res

        lines.append("-" * 66)
        lines.append("Ghi chu: Bam 'Chay' de xem loi giai toi uu tu A* (Manhattan).")
        self._set_result_text("\n".join(lines))

        # nap loi giai cua A* Manhattan de nguoi dung co the bam Chay xem luon
        if best_res is not None:
            self.result = best_res
            self.step_index = 0
            self.current_state = self.start_state
            self.step_label.config(text=f"Buoc: 0 / {best_res.steps}")
            self._render_board(self.current_state)

    def _show_step(self, new_index: int):
        """Hien thi trang thai tai buoc new_index."""
        if not self.result or not self.result.found:
            return
        prev_state = self.result.states[self.step_index]
        self.step_index = new_index
        self.current_state = self.result.states[self.step_index]

        self._render_board(self.current_state, prev_state=prev_state)
        self.step_label.config(text=f"Buoc: {self.step_index} / {self.result.steps}")

        if self.step_index == 0:
            self.move_info_label.config(text="Trang thai ban dau")
        else:
            move_name = self.result.path[self.step_index - 1]
            self.move_info_label.config(
                text=f"Nuoc di thu {self.step_index}: o trong di chuyen {move_name}"
            )
        self._update_heuristic_preview()

    def reset_animation(self):
        """Quay ve buoc 0."""
        self._stop_animation()
        if self.result and self.result.found:
            self._show_step(0)

    def prev_step(self):
        """Lui lai 1 buoc."""
        self._stop_animation()
        if self.result and self.result.found and self.step_index > 0:
            self._show_step(self.step_index - 1)

    def next_step(self):
        """Tien toi 1 buoc."""
        self._stop_animation()
        if self.result and self.result.found and self.step_index < self.result.steps:
            self._show_step(self.step_index + 1)

    def toggle_play(self):
        """Bat hoac tam dung che do tu dong chay tung buoc."""
        if not self.result or not self.result.found:
            messagebox.showinfo("Thong bao", "Vui long bam 'Giai ngay' truoc khi chay animation.")
            return

        if self.is_playing:
            self._stop_animation()
            return

        # neu dang o buoc cuoi thi quay lai buoc 0 roi moi chay
        if self.step_index >= self.result.steps:
            self._show_step(0)

        self.is_playing = True
        self.btn_play.config(text="Tam dung")
        self._schedule_next_step()

    def _schedule_next_step(self):
        """Lap lich buoc tiep theo cho animation."""
        if not self.is_playing or not self.result:
            return
        if self.step_index < self.result.steps:
            self._show_step(self.step_index + 1)
            delay = int(self.speed_var.get())
            self.after_id = self.root.after(delay, self._schedule_next_step)
        else:
            self._stop_animation()
            self.move_info_label.config(text="Hoan thanh! Da dat trang thai dich.")


def launch_gui():
    """Khoi chay cua so giao dien chinh."""
    root = tk.Tk()
    EightPuzzleGUI(root)
    root.mainloop()


if __name__ == "__main__":
    launch_gui()
