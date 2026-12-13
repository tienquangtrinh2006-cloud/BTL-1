"""
Script chay thuc nghiem so sanh 4 thuat toan:
- BFS
- DFS (gioi han do sau = 35)
- A* (Misplaced)
- A* (Manhattan)

Ket qua thuc nghiem va danh gia se duoc xuat ra thu muc con 'result/':
- result/experiment_results.csv
- result/experiment_results.json
- result/chart_expanded_nodes.png
- result/chart_execution_time.png
- result/chart_solution_length.png
- result/evaluation.md
- result/evaluation.txt
"""

import csv
import json
import os
from statistics import mean
from typing import Dict, List

import matplotlib

# dung backend Agg de xuat anh bieu do khong can mo cua so GUI
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from algorithms import ALGORITHM_LIST, solve
from puzzle import is_solvable


def run_all_experiments(
    data_path: str = "data/test_cases.json",
    result_dir: str = "result",
    dfs_max_depth: int = 35,
) -> Dict:
    """Chay toan bo bo test, luu bang so lieu, bieu do va bao cao danh gia vao thu muc result."""
    os.makedirs(result_dir, exist_ok=True)

    with open(data_path, "r", encoding="utf-8") as f:
        dataset = json.load(f)

    test_cases = dataset["test_cases"]
    unsolvable_case = dataset.get("unsolvable_case")

    rows: List[Dict] = []

    print("Dang chay thuc nghiem tren 10 bo test giai duoc...")
    for tc in test_cases:
        state = tuple(tc["state"])
        tc_id = tc["id"]
        difficulty = tc["difficulty"]
        optimal_steps = tc.get("optimal_steps", "")

        for algo in ALGORITHM_LIST:
            res = solve(algo, state, dfs_max_depth=dfs_max_depth)
            row = {
                "test_id": tc_id,
                "test_name": tc["name"],
                "difficulty": difficulty,
                "optimal_steps": optimal_steps,
                "algorithm": algo,
                "found": res.found,
                "steps": res.steps if res.found else None,
                "expanded": res.expanded,
                "generated": res.generated,
                "max_frontier": res.max_frontier,
                "time_ms": round(res.time_ms, 3),
                "note": res.note,
            }
            rows.append(row)
            print(
                f"  [{tc_id} - {difficulty:<10}] {algo:<15} | found={str(res.found):<5} "
                f"| steps={str(row['steps']):<4} | expanded={res.expanded:<7} | time={row['time_ms']:.2f} ms"
            )

    # kiem tra them ca khong giai duoc de chung minh ham is_solvable hoat dong dung
    unsolvable_check = None
    if unsolvable_case:
        u_state = tuple(unsolvable_case["state"])
        unsolvable_check = {
            "test_id": unsolvable_case["id"],
            "state": list(u_state),
            "is_solvable": is_solvable(u_state),
            "bfs_note": solve("BFS", u_state).note,
        }
        print(
            f"  [Kiem tra ca khong giai duoc] {unsolvable_case['id']}: "
            f"is_solvable={unsolvable_check['is_solvable']}"
        )

    # tinh thong ke tong hop theo tung thuat toan
    summary = _compute_summary(rows)

    # 1. xuat file CSV
    csv_path = os.path.join(result_dir, "experiment_results.csv")
    fieldnames = [
        "test_id",
        "test_name",
        "difficulty",
        "optimal_steps",
        "algorithm",
        "found",
        "steps",
        "expanded",
        "generated",
        "max_frontier",
        "time_ms",
        "note",
    ]
    with open(csv_path, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)

    # 2. xuat file JSON
    json_path = os.path.join(result_dir, "experiment_results.json")
    output_payload = {
        "dfs_max_depth": dfs_max_depth,
        "summary_by_algorithm": summary,
        "unsolvable_check": unsolvable_check,
        "detailed_results": rows,
    }
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(output_payload, f, indent=2, ensure_ascii=False)

    # 3. ve cac bieu do so sanh
    _plot_charts(test_cases, rows, result_dir)

    # 4. tao file bao cao danh gia (md va txt)
    report_text = _build_evaluation_report(
        test_cases, rows, summary, unsolvable_check, dfs_max_depth
    )
    md_path = os.path.join(result_dir, "evaluation.md")
    txt_path = os.path.join(result_dir, "evaluation.txt")
    with open(md_path, "w", encoding="utf-8") as f:
        f.write(report_text)
    with open(txt_path, "w", encoding="utf-8") as f:
        f.write(report_text)

    print(f"\nDa xuat toan bo ket qua thuc nghiem vao thu muc: {os.path.abspath(result_dir)}")
    return output_payload


def _compute_summary(rows: List[Dict]) -> Dict[str, Dict]:
    """Tinh cac chi so trung binh cho tung thuat toan."""
    summary: Dict[str, Dict] = {}
    for algo in ALGORITHM_LIST:
        algo_rows = [r for r in rows if r["algorithm"] == algo]
        solved_rows = [r for r in algo_rows if r["found"]]
        optimal_count = sum(
            1 for r in solved_rows if r["steps"] == r["optimal_steps"]
        )
        summary[algo] = {
            "total_cases": len(algo_rows),
            "solved_cases": len(solved_rows),
            "optimal_cases": optimal_count,
            "avg_steps_solved": round(mean([r["steps"] for r in solved_rows]), 2)
            if solved_rows
            else None,
            "avg_expanded_all": round(mean([r["expanded"] for r in algo_rows]), 2),
            "avg_time_ms_all": round(mean([r["time_ms"] for r in algo_rows]), 3),
            "max_expanded": max(r["expanded"] for r in algo_rows),
            "max_time_ms": max(r["time_ms"] for r in algo_rows),
        }
    return summary


def _plot_charts(test_cases: List[Dict], rows: List[Dict], result_dir: str):
    """Ve 3 bieu do so sanh: so trang thai mo rong, thoi gian thuc hien va do dai loi giai."""
    tc_ids = [f"{tc['id']}\n({tc['optimal_steps']}b)" for tc in test_cases]
    x = np.arange(len(tc_ids))
    width = 0.2

    colors = {
        "BFS": "#2563EB",
        "DFS": "#DC2626",
        "A* (Misplaced)": "#D97706",
        "A* (Manhattan)": "#16A34A",
    }

    # --- Bieu do 1: So trang thai da mo rong (dung thang log cho de nhin) ---
    fig, ax = plt.subplots(figsize=(11, 5.2))
    for i, algo in enumerate(ALGORITHM_LIST):
        vals = [
            max(1, r["expanded"])
            for r in rows
            if r["algorithm"] == algo
        ]
        ax.bar(x + (i - 1.5) * width, vals, width, label=algo, color=colors[algo])

    ax.set_yscale("log")
    ax.set_ylabel("So trang thai da mo rong (thang log)")
    ax.set_xlabel("Bo test (kem do sau toi uu)")
    ax.set_title("So sanh so trang thai da mo rong giua cac thuat toan")
    ax.set_xticks(x)
    ax.set_xticklabels(tc_ids)
    ax.grid(axis="y", linestyle="--", alpha=0.4)
    ax.legend()
    plt.tight_layout()
    plt.savefig(os.path.join(result_dir, "chart_expanded_nodes.png"), dpi=160)
    plt.close()

    # --- Bieu do 2: Thoi gian thuc hien (ms, thang log) ---
    fig, ax = plt.subplots(figsize=(11, 5.2))
    for i, algo in enumerate(ALGORITHM_LIST):
        vals = [
            max(0.01, r["time_ms"])
            for r in rows
            if r["algorithm"] == algo
        ]
        ax.bar(x + (i - 1.5) * width, vals, width, label=algo, color=colors[algo])

    ax.set_yscale("log")
    ax.set_ylabel("Thoi gian thuc hien (ms - thang log)")
    ax.set_xlabel("Bo test (kem do sau toi uu)")
    ax.set_title("So sanh thoi gian thuc hien giua cac thuat toan")
    ax.set_xticks(x)
    ax.set_xticklabels(tc_ids)
    ax.grid(axis="y", linestyle="--", alpha=0.4)
    ax.legend()
    plt.tight_layout()
    plt.savefig(os.path.join(result_dir, "chart_execution_time.png"), dpi=160)
    plt.close()

    # --- Bieu do 3: Do dai loi giai (so buoc) ---
    fig, ax = plt.subplots(figsize=(11, 5.2))
    for i, algo in enumerate(ALGORITHM_LIST):
        vals = [
            (r["steps"] if r["found"] else 0)
            for r in rows
            if r["algorithm"] == algo
        ]
        ax.bar(x + (i - 1.5) * width, vals, width, label=algo, color=colors[algo])

    ax.set_ylabel("Do dai loi giai (so buoc)")
    ax.set_xlabel("Bo test (kem do sau toi uu)")
    ax.set_title("So sanh do dai loi giai giua cac thuat toan (0 = khong tim thay)")
    ax.set_xticks(x)
    ax.set_xticklabels(tc_ids)
    ax.grid(axis="y", linestyle="--", alpha=0.4)
    ax.legend()
    plt.tight_layout()
    plt.savefig(os.path.join(result_dir, "chart_solution_length.png"), dpi=160)
    plt.close()


def _build_evaluation_report(
    test_cases: List[Dict],
    rows: List[Dict],
    summary: Dict[str, Dict],
    unsolvable_check: Dict,
    dfs_max_depth: int,
) -> str:
    """Tao bao cao ket qua thuc nghiem va phan tich uu nhuoc diem dang Markdown."""
    lines = [
        "# KET QUA THUC NGHIEM VA DANH GIA BAI TOAN 8-PUZZLE",
        "",
        "## 1. Thong tin thuc nghiem",
        f"- So bo test giai duoc: {len(test_cases)} (do sau toi uu tu 4 den 22 buoc, chia 3 muc: De, Trung binh, Kho).",
        f"- Cac thuat toan so sanh: BFS, DFS (gioi han do sau = {dfs_max_depth}), A* (Misplaced), A* (Manhattan).",
        "- Tieu chi do luong: Do dai loi giai (so buoc), So trang thai da mo rong, Thoi gian thuc hien (ms).",
        "",
        "## 2. Bang tong hop trung binh theo thuat toan",
        "",
        "| Thuat toan | Giai duoc | Dat toi uu | Do dai TB (buoc) | Mo rong TB | Thoi gian TB (ms) | Mo rong max |",
        "|---|---:|---:|---:|---:|---:|---:|",
    ]

    for algo in ALGORITHM_LIST:
        s = summary[algo]
        avg_steps = f"{s['avg_steps_solved']}" if s["avg_steps_solved"] is not None else "-"
        lines.append(
            f"| {algo} | {s['solved_cases']}/{s['total_cases']} | {s['optimal_cases']}/{s['total_cases']} "
            f"| {avg_steps} | {s['avg_expanded_all']} | {s['avg_time_ms_all']} | {s['max_expanded']} |"
        )

    lines.extend(
        [
            "",
            "## 3. Bang ket qua chi tiet tung bo test",
            "",
            "| Test | Muc do | Toi uu | Thuat toan | Tim thay | So buoc | Mo rong | Thoi gian (ms) |",
            "|---|---|---:|---|---|---:|---:|---:|",
        ]
    )

    for r in rows:
        steps_str = str(r["steps"]) if r["found"] else "-"
        found_str = "Co" if r["found"] else "Khong"
        lines.append(
            f"| {r['test_id']} | {r['difficulty']} | {r['optimal_steps']} | {r['algorithm']} "
            f"| {found_str} | {steps_str} | {r['expanded']} | {r['time_ms']:.2f} |"
        )

    if unsolvable_check:
        lines.extend(
            [
                "",
                "## 4. Kiem chung trang thai khong giai duoc",
                f"- Test `{unsolvable_check['test_id']}`: trang thai `{unsolvable_check['state']}`.",
                f"- Ket qua kiem tra so nghich the (`is_solvable`): `{unsolvable_check['is_solvable']}`.",
                f"- Phan hoi thuat toan: `{unsolvable_check['bfs_note']}` (dung ngay lap tuc, khong bi treo).",
            ]
        )

    lines.extend(
        [
            "",
            "## 5. Phan tich uu diem, han che cua tung thuat toan",
            "",
            "### 5.1. BFS (Breadth-First Search)",
            "- **Uu diem:**",
            "  - Hoan chinh (luon tim ra loi giai neu ton tai).",
            "  - Luon tim duoc loi giai toi uu (so buoc ngan nhat) vi chi phi moi buoc bang 1.",
            "  - Cai dat don gian, de kiem soat.",
            "- **Han che:**",
            "  - Khong su dung thong tin dinh huong (tim kiem mu), nen so trang thai mo rong tang theo ham mu theo do sau.",
            "  - Ton nhieu thoi gian va bo nho RAM o cac ca kho (tu 18-22 buoc tro len phai mo rong hang chuc nghin trang thai).",
            "",
            "### 5.2. DFS (Depth-First Search - co gioi han do sau)",
            "- **Uu diem:**",
            "  - Cai dat don gian, co the di nhanh xuong sau mot nhanh ma khong can luu toan bo cac muc rong nhu BFS.",
            "- **Han che:**",
            "  - Khong dam bao toi uu: thuong tim ra duong di dai hon nhieu so voi loi giai ngan nhat.",
            "  - Phu thuoc manh vao thu tu chon nhanh va tham so gioi han do sau (`max_depth`).",
            "  - De mo rong nhieu trang thai thua neu di nham nhanh sau khong chua dich.",
            "",
            "### 5.3. A* voi heuristic So o sai vi tri (Misplaced Tiles)",
            "- **Uu diem:**",
            "  - Hoan chinh va dam bao toi uu (do `h_misplaced` la heuristic chap nhan duoc - admissible).",
            "  - Giam dang ke so trang thai mo rong va thoi gian chay so voi BFS o cac ca trung binh va kho.",
            "- **Han che:**",
            "  - Uoc luong con kha long (chi dem so o sai chu khong tinh khoang cach can di), nen o cac ca kho van mo rong nhieu trang thai hon dang ke so voi Manhattan.",
            "",
            "### 5.4. A* voi heuristic Khoang cach Manhattan",
            "- **Uu diem:**",
            "  - Hieu qua nhat trong 4 thuat toan thu nghiem.",
            "  - Hoan chinh, luon tim duoc loi giai toi uu (admissible va consistent).",
            "  - Heuristic chat hon Misplaced (`h_manhattan(n) >= h_misplaced(n)` voi moi trang thai n), giup cat tia khong gian tim kiem cuc manh: so trang thai mo rong va thoi gian giam hang chuc den hang tram lan so voi BFS.",
            "- **Han che:**",
            "  - Van ton chi phi bo nho luu tap `open` va `closed` neu mo rong sang bai toan lon hon nhu 15-puzzle (khi do thuong dung IDA*).",
            "",
            "## 6. Ket luan",
            "- Voi bai toan 8-puzzle, **A* ket hop heuristic khoang cach Manhattan** la lua chon tot nhat, vua dam bao tim duoc duong di ngan nhat, vua dat toc do nhanh va mo rong it trang thai nhat.",
        ]
    )

    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    run_all_experiments()
