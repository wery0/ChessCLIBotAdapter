# import math
import math
import time

import pyautogui
from collections import defaultdict
from PIL import Image, ImageGrab

# def progression_bar(total_time=10):
#     num_bar = 50
#     sleep_intvl = total_time / num_bar
#     print("start: ")
#     for i in range(1, num_bar):
#         print("\r", end="")
#         print("{:.1%} ".format(i / num_bar), "-" * i, end="")
#         time.sleep(sleep_intvl)


def draw_circle(pixels, x, y, rr, t, c):
    n, m = len(pixels), len(pixels[0])
    def put(i, j):
        if 0 <= i < n and 0 <= j < m:
            pixels[i][j] = c
    def paint(i, j):
        put(i, j)
        put(x - y + j, y - x + i)
    def fbj(i, r):
        if abs(i - x) > r:
            return min(m - 1, y)
        A, B, C = 1, -2 * y, y ** 2 + (x - i) ** 2 - r ** 2
        D = B * B - 4 * A * C
        assert D >= 0
        return int(round((-B - D ** 0.5) / (2 * A)))
    for i in range(x - rr - t // 2, min(n, x + rr + (t + 1) // 2 + 1)):
        bj1 = fbj(i, rr + (t + 1) // 2)
        bj2 = fbj(i, rr - t // 2)
        assert bj1 <= bj2
        for j in range(bj1, bj2 + 1):
            paint(i, j)
            paint(i, y * 2 - j)
            paint(x * 2 - i, j)
            paint(x * 2 - i, y * 2 - j)


def draw_rectangle(pixels, _x1, _y1, _x2, _y2, t, c):
    assert _x1 <= _x2 and _y1 <= _y2
    n, m = len(pixels), len(pixels[0])
    for u in range(-(t//2), (t + 1) // 2 + 1):
        x1, y1, x2, y2 = _x1 - u, _y1 - u, _x2 + u, _y2 + u
        for x in range(x1, min(n, x2 + 1)):
            pixels[x][y1] = c
            pixels[x][y2] = c
        for y in range(y1, min(m, y2 + 1)):
            pixels[x1][y] = c
            pixels[x2][y] = c


def merge_colors(c1, c2):
    assert len(c1) == len(c2)
    return tuple((i + j) // 2 for i, j in zip(c1, c2))


def dist(c1, c2):
    assert len(c1) == len(c2)
    return sum(abs(i - j) for i, j in zip(c1, c2))


def read_initial_board(board, init_pos):
    n = len(init_pos)
    assert all(len(i) == n for i in init_pos)
    pic = Image.open("images/scr.png")
    data = pic.getdata()
    pixels = [[data[i * pic.width + j] for j in range(pic.width)] for i in range(pic.height)]
    sx, sy, dx, dy = board
    white_cell_col = pixels[sx + dx // 2][sy + 3]
    black_cell_col = pixels[sx + dx + dx // 2][sy + 3]
    col_cnts = [[defaultdict(int) for j in range(n)] for i in range(n)]
    for i in range(n):
        for j in range(n):
            x1, y1 = sx + dx * i, sy + dy * j
            x2, y2 = x1 + dx, y1 + dy
            cell_pix = pixels[x1 + dx // 2][y1 + 3]
            cell_color = 0 if dist(black_cell_col, cell_pix) < dist(white_cell_col, cell_pix) else 1
            assert (i + j + 1) % 2 == cell_color
            cx1, cy1 = x1 + dx // 4, y1 + dy // 4
            cx2, cy2 = x2 - dx // 4, y2 - dy // 4
            for x in range(cx1, cx2):
                for y in range(cy1, cy2):
                    p = pixels[x][y]
                    if min(dist(black_cell_col, p), dist(white_cell_col, p)) < 3:
                        continue
                    col_cnts[i][j][p] += 1
                    # draw_rectangle(pixels, x1 + dx // 4, y1 + dy // 4, x2 - dx // 4, y2 - dy // 4, 1, (255, 0, 0))
                    # pixels[x][y] = merge_colors(pixels[x][y], c)
    total_col_cnt = defaultdict(int)
    for i in range(n):
        for j in range(n):
            for col, cnt in col_cnts[i][j].items():
                total_col_cnt[col] += cnt
    total_col_cnt = sorted([(col, cnt) for col, cnt in total_col_cnt.items()], key=lambda i: -i[1])
    assert len(total_col_cnt) >= 2
    total_col_cnt = [col for col, cnt in total_col_cnt][:2]
    res = dict()
    for i in range(n):
        for j in range(n):
            cols = [(col, cnt) for col, cnt in col_cnts[i][j].items() if col in total_col_cnt]
            for col in total_col_cnt:
                if col not in [c for c, cnt in cols]:
                    cols.append((col, 0))
            cols = sorted(cols)
            if init_pos[i][j] not in res:
                res[init_pos[i][j]] = cols
            assert res[init_pos[i][j]] == cols
    for piece, cols in res.items():
        print(piece, cols)
    # pic.putdata([pixels[i // pic.width][i % pic.width] for i in range(pic.height * pic.width)])
    # pic.save("images/scr3.png")
    return res


def find_chessboards(pairs, n = 8):
    assert n > 1
    spairs = set(pairs)

    def is_good(cut, u):
        return (all(j[u] == cut[0][u] for j in cut) and
                all(cut[i + 1][u ^ 1] - cut[i][u ^ 1] == cut[1][u ^ 1] - cut[0][u ^ 1] for i in range(n - 2)))

    hor = []
    ptoh = defaultdict(list)
    pairs.sort(key=lambda p: (p[0], p[1]))
    for i in range(len(pairs) - n + 2):
        cut = pairs[i: i + n - 1]
        if is_good(cut, 0):
            for p in cut: ptoh[p].append(len(hor))
            hor.append(cut)

    ver = []
    ptov = defaultdict(list)
    pairs.sort(key=lambda p: (p[1], p[0]))
    for i in range(len(pairs) - n + 2):
        cut = pairs[i: i + n - 1]
        if is_good(cut, 1):
            for p in cut: ptov[p].append(len(ver))
            ver.append(cut)

    chessboards = set()
    for p in pairs:
        for ni in ptov[p]:
            for nj in ptoh[p]:
                i = ver[ni]
                j = hor[nj]
                dx = i[1][0] - i[0][0]
                dy = j[1][1] - j[0][1]
                sx = min(i[u][0] for u in range(n - 1))
                sy = min(j[u][1] for u in range(n - 1))
                cb = (sx - dx + 1, sy - dy + 1, dx, dy)
                if cb in chessboards: continue
                bad = 0
                for x in range(n - 1):
                    if bad > 8: break
                    for y in range(n - 1):
                        (a, b) = sx + x * dx, sy + y * dy
                        bad += (a, b) not in spairs
                if bad <= 8:
                    chessboards.add(cb)
    return list(chessboards)


def go():
    # time.sleep(0.5)
    # pic = ImageGrab.grab(bbox=(600, 230, 1240, 880))
    # pic = ImageGrab.grab(bbox=(10, 100, 100, 500))
    # pic = ImageGrab.grab(include_layered_windows=True, all_screens=True)
    # pic = Image.open("images/scr.png")
    pic = ImageGrab.grabclipboard()
    # pic.save("images/scr.png")
    # pic.show()
    print(f'{pic.height} x {pic.width}')
    data = pic.getdata()
    pixels = [[data[i * pic.width + j] for j in range(pic.width)] for i in range(pic.height)]
    pairs = []
    K = 1
    for i in range(pic.height - K * 2 + 1):
        for j in range(pic.width - K * 2 + 1):
            if pixels[i][j] == pixels[i][j + K] or pixels[i][j] == pixels[i + K][j] or pixels[i + K][j + K] == \
                    pixels[i][j + K] or pixels[i + K][j + K] == pixels[i + K][j]:
                continue
            is_good = 1
            for dx in range(K * 2):
                for dy in range(K * 2):
                    must = pixels[i][j + (dx // K + dy // K) % 2 * K]
                    if pixels[i + dx][j + dy] != must:
                        is_good = 0
                        break
                if not is_good:
                    break
            if is_good:
                pairs.append((i, j))
    print(len(pairs))
    for (i, p) in enumerate(pairs):
        if i and p[0] != pairs[i - 1][0]:
            print()
        print(p, end=' ' if i + 1 < len(pairs) else '\n')
    boards = find_chessboards(pairs, 8)
    for board in boards:
        sx,sy,dx,dy = board
        print("Chessboard:", sx,sy,dx,dy)
        draw_rectangle(pixels, sx, sy, sx + dx * 8, sy + dy * 8, 5, (0, 255, 0))
    for x, y in pairs:
        draw_circle(pixels, x + K // 2, y + K // 2,10, 4,(255, 0, 0))
    pic.putdata([pixels[i // pic.width][i % pic.width] for i in range(pic.height * pic.width)])
    pic.save("images/scr2.png")
    return boards


# boards = go()
boards = [(175, 595, 81, 81)]
assert len(boards) == 1
board = boards[0]
initial_position = [
    "rnbqkbnr",
    "pppppppp",
    "........",
    "........",
    "........",
    "........",
    "PPPPPPPP",
    "RNBQKBNR"
]
pieces = read_initial_board(board, initial_position)


