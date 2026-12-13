"""
Diem khoi chay chinh cua chuong trinh giai bai toan 8-puzzle.
Cach dung:
- python main.py              : Mo giao dien do hoa Tkinter
- python main.py --benchmark  : Chay thuc nghiem va xuat ket qua vao thu muc result/
- python main.py --cli        : Chay demo nhanh tren terminal
"""

import argparse
from algorithms import ALGORITHM_LIST, solve
from puzzle import format_board
from run_experiments import run_all_experiments


def run_cli_demo():
    """Chay thu nhanh ca 4 thuat toan tren 1 trang thai mau va in ra terminal."""
    sample_state = (5, 8, 2, 1, 7, 3, 0, 4, 6)
    print("Trang thai ban dau:")
    print(format_board(sample_state))
    print("\nKet qua chay 4 thuat toan:")
    for algo in ALGORITHM_LIST:
        res = solve(algo, sample_state)
        print(
            f"- {algo:<15} | found={res.found} | steps={res.steps:<3} "
            f"| expanded={res.expanded:<6} | time={res.time_ms:.2f} ms"
        )


def main():
    parser = argparse.ArgumentParser(description="Chuong trinh giai bai toan 8-puzzle")
    parser.add_argument(
        "--benchmark",
        action="store_true",
        help="Chay thuc nghiem tren bo test va xuat ket qua ra thu muc result/",
    )
    parser.add_argument(
        "--cli",
        action="store_true",
        help="Chay demo nhanh tren terminal",
    )
    args = parser.parse_args()

    if args.benchmark:
        run_all_experiments()
    elif args.cli:
        run_cli_demo()
    else:
        # import gui o day de tranh load tkinter khi chi chay benchmark
        from gui import launch_gui

        launch_gui()


if __name__ == "__main__":
    main()
