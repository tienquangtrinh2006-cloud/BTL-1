# KET QUA THUC NGHIEM VA DANH GIA BAI TOAN 8-PUZZLE

## 1. Thong tin thuc nghiem
- So bo test giai duoc: 10 (do sau toi uu tu 4 den 22 buoc, chia 3 muc: De, Trung binh, Kho).
- Cac thuat toan so sanh: BFS, DFS (gioi han do sau = 35), A* (Misplaced), A* (Manhattan).
- Tieu chi do luong: Do dai loi giai (so buoc), So trang thai da mo rong, Thoi gian thuc hien (ms).

## 2. Bang tong hop trung binh theo thuat toan

| Thuat toan | Giai duoc | Dat toi uu | Do dai TB (buoc) | Mo rong TB | Thoi gian TB (ms) | Mo rong max |
|---|---:|---:|---:|---:|---:|---:|
| BFS | 10/10 | 10/10 | 13 | 11470.4 | 26.423 | 66699 |
| DFS | 10/10 | 2/10 | 30.2 | 30233.8 | 79.35 | 102559 |
| A* (Misplaced) | 10/10 | 10/10 | 13 | 1307.3 | 6.74 | 8432 |
| A* (Manhattan) | 10/10 | 10/10 | 13 | 62.2 | 0.493 | 278 |

## 3. Bang ket qua chi tiet tung bo test

| Test | Muc do | Toi uu | Thuat toan | Tim thay | So buoc | Mo rong | Thoi gian (ms) |
|---|---|---:|---|---|---:|---:|---:|
| TC01 | De | 4 | BFS | Co | 4 | 15 | 0.10 |
| TC01 | De | 4 | DFS | Co | 34 | 102559 | 268.87 |
| TC01 | De | 4 | A* (Misplaced) | Co | 4 | 4 | 0.06 |
| TC01 | De | 4 | A* (Manhattan) | Co | 4 | 4 | 0.06 |
| TC02 | De | 6 | BFS | Co | 6 | 43 | 0.10 |
| TC02 | De | 6 | DFS | Co | 30 | 97 | 0.25 |
| TC02 | De | 6 | A* (Misplaced) | Co | 6 | 6 | 0.04 |
| TC02 | De | 6 | A* (Manhattan) | Co | 6 | 6 | 0.06 |
| TC03 | De | 8 | BFS | Co | 8 | 92 | 0.18 |
| TC03 | De | 8 | DFS | Co | 34 | 49869 | 127.40 |
| TC03 | De | 8 | A* (Misplaced) | Co | 8 | 8 | 0.06 |
| TC03 | De | 8 | A* (Manhattan) | Co | 8 | 8 | 0.07 |
| TC04 | Trung binh | 10 | BFS | Co | 10 | 339 | 0.62 |
| TC04 | Trung binh | 10 | DFS | Co | 34 | 23509 | 59.69 |
| TC04 | Trung binh | 10 | A* (Misplaced) | Co | 10 | 25 | 0.14 |
| TC04 | Trung binh | 10 | A* (Manhattan) | Co | 10 | 10 | 0.09 |
| TC05 | Trung binh | 12 | BFS | Co | 12 | 912 | 1.79 |
| TC05 | Trung binh | 12 | DFS | Co | 32 | 1598 | 3.96 |
| TC05 | Trung binh | 12 | A* (Misplaced) | Co | 12 | 56 | 0.24 |
| TC05 | Trung binh | 12 | A* (Manhattan) | Co | 12 | 12 | 0.10 |
| TC06 | Trung binh | 14 | BFS | Co | 14 | 1852 | 3.37 |
| TC06 | Trung binh | 14 | DFS | Co | 34 | 15489 | 39.47 |
| TC06 | Trung binh | 14 | A* (Misplaced) | Co | 14 | 179 | 0.74 |
| TC06 | Trung binh | 14 | A* (Manhattan) | Co | 14 | 14 | 0.12 |
| TC07 | Trung binh | 16 | BFS | Co | 16 | 6055 | 11.51 |
| TC07 | Trung binh | 16 | DFS | Co | 16 | 47332 | 130.87 |
| TC07 | Trung binh | 16 | A* (Misplaced) | Co | 16 | 581 | 2.32 |
| TC07 | Trung binh | 16 | A* (Manhattan) | Co | 16 | 75 | 0.51 |
| TC08 | Kho | 18 | BFS | Co | 18 | 11765 | 22.66 |
| TC08 | Kho | 18 | DFS | Co | 34 | 4355 | 11.22 |
| TC08 | Kho | 18 | A* (Misplaced) | Co | 18 | 1185 | 4.43 |
| TC08 | Kho | 18 | A* (Manhattan) | Co | 18 | 124 | 0.81 |
| TC09 | Kho | 20 | BFS | Co | 20 | 26932 | 52.24 |
| TC09 | Kho | 20 | DFS | Co | 20 | 7857 | 19.82 |
| TC09 | Kho | 20 | A* (Misplaced) | Co | 20 | 2597 | 11.94 |
| TC09 | Kho | 20 | A* (Manhattan) | Co | 20 | 91 | 0.64 |
| TC10 | Kho | 22 | BFS | Co | 22 | 66699 | 171.66 |
| TC10 | Kho | 22 | DFS | Co | 34 | 49673 | 131.95 |
| TC10 | Kho | 22 | A* (Misplaced) | Co | 22 | 8432 | 47.43 |
| TC10 | Kho | 22 | A* (Manhattan) | Co | 22 | 278 | 2.46 |

## 4. Kiem chung trang thai khong giai duoc
- Test `TC_UNSOLVABLE`: trang thai `[1, 2, 3, 4, 5, 6, 8, 7, 0]`.
- Ket qua kiem tra so nghich the (`is_solvable`): `False`.
- Phan hoi thuat toan: `Trang thai khong giai duoc` (dung ngay lap tuc, khong bi treo).

## 5. Phan tich uu diem, han che cua tung thuat toan

### 5.1. BFS (Breadth-First Search)
- **Uu diem:**
  - Hoan chinh (luon tim ra loi giai neu ton tai).
  - Luon tim duoc loi giai toi uu (so buoc ngan nhat) vi chi phi moi buoc bang 1.
  - Cai dat don gian, de kiem soat.
- **Han che:**
  - Khong su dung thong tin dinh huong (tim kiem mu), nen so trang thai mo rong tang theo ham mu theo do sau.
  - Ton nhieu thoi gian va bo nho RAM o cac ca kho (tu 18-22 buoc tro len phai mo rong hang chuc nghin trang thai).

### 5.2. DFS (Depth-First Search - co gioi han do sau)
- **Uu diem:**
  - Cai dat don gian, co the di nhanh xuong sau mot nhanh ma khong can luu toan bo cac muc rong nhu BFS.
- **Han che:**
  - Khong dam bao toi uu: thuong tim ra duong di dai hon nhieu so voi loi giai ngan nhat.
  - Phu thuoc manh vao thu tu chon nhanh va tham so gioi han do sau (`max_depth`).
  - De mo rong nhieu trang thai thua neu di nham nhanh sau khong chua dich.

### 5.3. A* voi heuristic So o sai vi tri (Misplaced Tiles)
- **Uu diem:**
  - Hoan chinh va dam bao toi uu (do `h_misplaced` la heuristic chap nhan duoc - admissible).
  - Giam dang ke so trang thai mo rong va thoi gian chay so voi BFS o cac ca trung binh va kho.
- **Han che:**
  - Uoc luong con kha long (chi dem so o sai chu khong tinh khoang cach can di), nen o cac ca kho van mo rong nhieu trang thai hon dang ke so voi Manhattan.

### 5.4. A* voi heuristic Khoang cach Manhattan
- **Uu diem:**
  - Hieu qua nhat trong 4 thuat toan thu nghiem.
  - Hoan chinh, luon tim duoc loi giai toi uu (admissible va consistent).
  - Heuristic chat hon Misplaced (`h_manhattan(n) >= h_misplaced(n)` voi moi trang thai n), giup cat tia khong gian tim kiem cuc manh: so trang thai mo rong va thoi gian giam hang chuc den hang tram lan so voi BFS.
- **Han che:**
  - Van ton chi phi bo nho luu tap `open` va `closed` neu mo rong sang bai toan lon hon nhu 15-puzzle (khi do thuong dung IDA*).

## 6. Ket luan
- Voi bai toan 8-puzzle, **A* ket hop heuristic khoang cach Manhattan** la lua chon tot nhat, vua dam bao tim duoc duong di ngan nhat, vua dat toc do nhanh va mo rong it trang thai nhat.
