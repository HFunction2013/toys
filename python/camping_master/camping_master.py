#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
《露营达人》Camping Master —— 基于经典谜题「帐篷与树 / Tents and Trees」的 pygame 实现

============================== 规则 ==============================
树都一样，没有等级之分。两种帐篷谁都能用，区别只在占地大小：
    单帐篷 —— 占 1 格
    大帐篷 —— 占 2 格（横或竖连成一体的「一顶」）

规则 1 · 每棵树都要挨着帐篷：只在正上 / 正下 / 正左 / 正右，斜角不算。
规则 2 · 每顶帐篷也要挨着至少一棵树：不能把帐篷丢在荒地上。
规则 3 · 帐篷和帐篷不能挨着：上下、左右、斜角都不行。
        唯一例外是同一顶大帐篷自己的两格。
规则 4 · 每行 / 每列开头的数字 = 这一行 / 这一列被帐篷占用的格子总数。
        大帐篷横放→同一行算 2 格；竖放→上下两行各算 1 格。

要用几顶大帐篷不显示给玩家（可以从「行列数字之和 − 树的棵数」推出来），
所以「唯一解」一律按玩家看得见的约束来判定，见 solve()。

============================== 操作 ==============================
左键「点一下」   空 → 单帐篷 → ✕草地 → 空
左键「拖一下」   从格子往任意方向拖 → 沿该方向放下大帐篷（占 2 格）
右键             清空（点中大帐篷则整顶撤掉）
N 新关卡  R 重置  H 提示  A 揭晓答案  D 换难度  C 自定义  T 辅助点
Tab 完整规则  1~4 选预设难度  Esc 退出

运行： pip install pygame && python3 camping_master.py
"""

import os
import random
import sys
import time

try:
    import pygame
except ImportError:
    sys.exit("缺少 pygame，请先安装：  pip install pygame")

# ---------------------------------------------------------------- 常量

DIRS = ((-1, 0), (1, 0), (0, -1), (0, 1))
WIN_W, WIN_H = 1060, 840

C_BG = (245, 242, 232)
C_PANEL = (255, 253, 247)
C_LINE = (176, 168, 150)
C_TEXT = (58, 54, 48)
C_TEXT_DIM = (140, 132, 118)
C_GRASS_A = (172, 209, 126)
C_GRASS_B = (159, 198, 114)
C_GRASS_C = (188, 220, 145)
C_TREE = (46, 125, 50)
C_TREE_DARK = (30, 92, 38)
C_TRUNK = (110, 74, 44)
C_TENT = (250, 240, 214)
C_TENT_EDGE = (196, 138, 60)
C_TENT_DOOR = (110, 74, 44)
C_OK = (46, 160, 80)
C_OK_SOFT = (226, 244, 232)
C_BAD = (222, 74, 60)
C_HINT = (238, 178, 40)
C_SHADOW = (120, 100, 70)

# 难度档位：(名称, 边长, 树的棵数)
# 树数 = 帐篷顶数 —— 这是唯一的难度旋钮。大帐篷 / 单帐篷各几顶由生成器随机决定，
# 不显示给玩家，也不参与通关判定（relaxed）。
DIFFICULTIES = [
    ("入门 5×5", 5, 6),
    ("标准 7×7", 7, 9),
    ("进阶 8×8", 8, 12),
    ("达人 9×9", 9, 15),
]
CUSTOM = len(DIFFICULTIES)          # 自定义档位的下标

SIZE_MIN, SIZE_MAX = 5, 20          # 自定义棋盘边长范围


# ---------------------------------------------------------------- 字体

FONT_CACHE = {}
_FONT_PATH_CACHE = {}


def _find_font(bold=False):
    pats = [
        "/usr/share/fonts/truetype/noto/NotoSansSC-%s.ttf",
        "/usr/share/fonts/opentype/noto/NotoSansCJK-%s.ttc",
        "/usr/share/fonts/truetype/wqy/wqy-microhei.ttc",
        "/usr/share/fonts/truetype/wqy-microhei.ttc",
        "/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc",
        "/System/Library/Fonts/PingFang.ttc",
        "C:/Windows/Fonts/msyh.ttc",
        "C:/Windows/Fonts/msyh.ttf",
        "C:/Windows/Fonts/simhei.ttf",
    ]
    style = "Bold" if bold else "Regular"
    for pat in pats:
        path = pat % style if "%s" in pat else pat
        if os.path.exists(path):
            return path
    return None


def font(size, bold=False):
    key = (size, bold)
    if key in FONT_CACHE:
        return FONT_CACHE[key]
    if bold not in _FONT_PATH_CACHE:
        _FONT_PATH_CACHE[bold] = _find_font(bold)
    path = _FONT_PATH_CACHE[bold]
    f = None
    if path:
        try:
            f = pygame.font.Font(path, size)
        except Exception:
            f = None
    if f is None:
        for fam in ("Microsoft YaHei", "PingFang SC", "Noto Sans CJK SC",
                    "WenQuanYi Micro Hei", "SimHei", "Heiti SC"):
            hit = pygame.font.match_font(fam, bold=bold)
            if hit:
                try:
                    f = pygame.font.Font(hit, size)
                    break
                except Exception:
                    f = None
    if f is None:
        f = pygame.font.Font(None, size)
    FONT_CACHE[key] = f
    return f


def text(surf, s, size, color, pos, bold=False, anchor="center"):
    img = font(size, bold).render(s, True, color)
    r = img.get_rect()
    setattr(r, anchor, pos)
    surf.blit(img, r)
    return r


# ---------------------------------------------------------------- 小工具


def popcount(m):
    return bin(m).count("1")


def bits(m):
    out = []
    while m:
        b = m & -m
        out.append(b.bit_length() - 1)
        m ^= b
    return out


def in_grid(r, c, n):
    return 0 <= r < n and 0 <= c < n


def clamp(v, lo, hi):
    return max(lo, min(hi, v))


# ---------------------------------------------------------------- 谜题数据结构


class Puzzle:
    """trees: 树的坐标集合（树都一样，没有等级之分）
    solution: [(cells_tuple, kind), ...]   kind ∈ {'small', 'big'}"""

    def __init__(self, n, trees, row_hints, col_hints, solution):
        self.n = n
        self.trees = trees
        self.row_hints = row_hints
        self.col_hints = col_hints
        self.solution = solution

    @property
    def cell_budget(self):
        """帐篷占用的格子总数 —— 就是行列提示之和，本来就是公开信息。"""
        return sum(self.row_hints)


# ---------------------------------------------------------------- 校验


def tent_conflicts(tents):
    """返回「与其他帐篷 8 邻域相撞」的格子集合。同一顶帐篷自己的两格不算。"""
    bad = set()
    owner = {}
    for cells, _k in tents:
        for cell in cells:
            owner[cell] = cells
    for cell, own in owner.items():
        r, c = cell
        for dr in (-1, 0, 1):
            for dc in (-1, 0, 1):
                if dr == 0 and dc == 0:
                    continue
                q = (r + dr, c + dc)
                if q in owner and owner[q] is not own:
                    bad.add(cell)
                    bad.add(q)
    return bad


def orphan_tents(tents, trees):
    """返回「一棵树都没挨着」的帐篷下标集合。"""
    out = set()
    for i, (cells, _k) in enumerate(tents):
        touches = False
        for cell in cells:
            for dr, dc in DIRS:
                if (cell[0] + dr, cell[1] + dc) in trees:
                    touches = True
                    break
            if touches:
                break
        if not touches:
            out.add(i)
    return out


def lonely_trees(tents, trees):
    """返回「旁边一顶帐篷都没有」的树集合。"""
    covered = set()
    for cells, _k in tents:
        for cell in cells:
            for dr, dc in DIRS:
                q = (cell[0] + dr, cell[1] + dc)
                if q in trees:
                    covered.add(q)
    return set(trees) - covered


def validate(puzzle, tents):
    """tents 是否是这个关卡的合法解 —— 只查玩家看得见的约束。

    大帐篷 / 单帐篷各几顶不参与判定（数量是隐藏信息）。
    """
    # 帐篷不能压在树上
    for cells, _k in tents:
        for cell in cells:
            if cell in puzzle.trees:
                return False

    # 每行 / 每列的占用格子数
    for r in range(puzzle.n):
        got = sum(len([c for c in cells if c[0] == r]) for cells, _k in tents)
        if got != puzzle.row_hints[r]:
            return False
    for c in range(puzzle.n):
        got = sum(len([x for x in cells if x[1] == c]) for cells, _k in tents)
        if got != puzzle.col_hints[c]:
            return False

    # 帐篷之间不能挨着
    if tent_conflicts(tents):
        return False
    # 每顶帐篷都要挨着至少一棵树
    if orphan_tents(tents, puzzle.trees):
        return False
    # 每棵树都要挨着至少一顶帐篷
    if lonely_trees(tents, puzzle.trees):
        return False
    return True


# ---------------------------------------------------------------- 求解器
#
# 逐行枚举：一行内被占用的列，其连续段长度只能是 1 或 2
#   段长 2 → 横放大帐篷
#   段长 1 → 单帐篷 / 竖放大帐篷的上半格 / 下半格
# 竖帐篷的下半格由「与上一行的交集」决定，上半格由「与下一行的交集」决定。
# 约束只有可见的那几条；帐篷顶数 / 种类不参与（deadline 剪枝保证每棵树被覆盖）。

_ROW_TABLE = {}


def _row_table(n):
    """k -> [(mask, single_mask, runs), ...]"""
    if n in _ROW_TABLE:
        return _ROW_TABLE[n]
    table = {}
    for mask in range(1 << n):
        runs = []
        c = 0
        while c < n:
            if mask >> c & 1:
                L = 0
                while c + L < n and (mask >> (c + L) & 1):
                    L += 1
                runs.append((c, L))
                c += L
            else:
                c += 1
        if any(L > 2 for _s, L in runs):
            continue
        single_mask = 0
        for st, L in runs:
            if L == 1:
                single_mask |= 1 << st
        table.setdefault(popcount(mask), []).append((mask, single_mask, tuple(runs)))
    _ROW_TABLE[n] = table
    return table


class _SolveTimeout(Exception):
    """单次求解超时 —— 换一组布局重试，别让窗口卡死。"""


def solve(puzzle, limit=2, deadline=None):
    """逐行回溯求解，最多找 limit 个解。

    deadline 是绝对时间戳（time.perf_counter 口径）；到点就抛 _SolveTimeout，
    让生成器能及时跳到下一组布局，避免一次搜索把界面卡住好几秒。

    只施加「玩家看得见的」约束：行列数字 / 帐篷互不相邻 / 帐篷贴树 / 树被贴。
    大帐篷、单帐篷各要几顶是隐藏信息，不参与求解 —— 这样筛出的「唯一解」，
    才是玩家只靠可见信息就能推出来的唯一解。
    """
    n = puzzle.n
    trees = puzzle.trees
    table = _row_table(n)

    tree_mask = [0] * n
    for (tr, tc) in trees:
        tree_mask[tr] |= 1 << tc
    row_cands = [[c for c in table.get(puzzle.row_hints[r], []) if not (c[0] & tree_mask[r])]
                 for r in range(n)]
    if any(not c for c in row_cands):
        return []

    col_hints = puzzle.col_hints
    # adj[r][c]：这个格子正交相邻有树吗
    adj = [[False] * n for _ in range(n)]
    for (tr, tc) in trees:
        for dr, dc in DIRS:
            q = (tr + dr, tc + dc)
            if in_grid(q[0], q[1], n):
                adj[q[0]][q[1]] = True
    # 每棵树最晚能被哪一行覆盖（用来提前剪枝）
    by_deadline = {}
    for t in trees:
        rows = [t[0] + dr for dr, dc in DIRS
                if in_grid(t[0] + dr, t[1] + dc, n) and (t[0] + dr, t[1] + dc) not in trees]
        if not rows:
            return []                       # 有树被树围死，无解
        by_deadline.setdefault(max(rows), []).append(t)

    solutions = []
    col_counts = [0] * n
    covered = set()

    def finalize(row, cand, inter_up, inter_down):
        """结算第 row 行，返回这行起步的帐篷列表；None 表示不合法（有帐篷没挨着树）。"""
        _mask, _single_mask, runs = cand
        tents = []
        for st, L in runs:
            if L == 2:
                cells = ((row, st), (row, st + 1))
                kind = "big"
                touch = adj[row][st] or adj[row][st + 1]
            else:
                cc = st
                if inter_up >> cc & 1:
                    continue                # 竖帐篷下半格，上一行已结算
                if inter_down >> cc & 1:
                    cells = ((row, cc), (row + 1, cc))
                    kind = "big"
                    touch = adj[row][cc] or adj[row + 1][cc]
                else:
                    cells = ((row, cc),)
                    kind = "small"
                    touch = adj[row][cc]
            if not touch:                   # 规则 2：帐篷必须挨着树
                return None
            tents.append((cells, kind))
        return tents

    def covered_by(batch):
        out = set()
        for cells, _kind in batch:
            for cell in cells:
                for dr, dc in DIRS:
                    q = (cell[0] + dr, cell[1] + dc)
                    if q in trees:
                        out.add(q)
        return out

    def push_cols(mask, delta):
        for cc in bits(mask):
            col_counts[cc] += delta

    def cols_ok(rows_left):
        for cc in range(n):
            if col_counts[cc] > col_hints[cc]:
                return False
            if col_hints[cc] - col_counts[cc] > rows_left:
                return False
        return True

    def deadline_ok(r):
        """第 0..r 行已结算完，检查最晚只能在第 r 行被覆盖的树。"""
        for t in by_deadline.get(r, ()):
            if t not in covered:
                return False
        return True

    ticks = [0]

    def tick():
        ticks[0] += 1
        if ticks[0] >= 4096:
            ticks[0] = 0
            if deadline is not None and time.perf_counter() > deadline:
                raise _SolveTimeout

    def dfs(r, prev_mask, prev_cand, inter_up, tents):
        tick()
        if len(solutions) >= limit:
            return

        if r == n:
            t = finalize(n - 1, prev_cand, inter_up, 0)
            if t is None:
                return
            push_cols(prev_cand[0], 1)
            try:
                if not cols_ok(0):
                    return
                new_cov = covered_by(t) - covered
                covered.update(new_cov)
                try:
                    if deadline_ok(n - 1) and len(covered) == len(trees):
                        solutions.append(tents + t)
                finally:
                    covered.difference_update(new_cov)
            finally:
                push_cols(prev_cand[0], -1)
            return

        # 进入 dfs(r) 时，第 0..r-2 行已结算完（第 r-1 行还没结算）
        if r >= 2 and not deadline_ok(r - 2):
            return

        for cand in row_cands[r]:
            mask, single_mask, _runs = cand
            inter = prev_mask & mask                 # A_{r-1} ∩ A_r
            if inter & ~single_mask:
                continue
            if r == 0:
                dfs(r + 1, mask, cand, 0, tents)
                continue
            if inter & ~prev_cand[1]:
                continue
            if inter_up & inter:
                continue                             # 同一列不能连着两行都跨竖帐篷
            # 跨行：不同帐篷的格子必须错开至少 2 列
            A = mask & ~inter
            B = prev_mask & ~inter
            clash = False
            for cc in bits(A):
                forbid = 1 << cc
                if cc > 0:
                    forbid |= 1 << (cc - 1)
                if cc + 1 < n:
                    forbid |= 1 << (cc + 1)
                if B & forbid:
                    clash = True
                    break
            if clash:
                continue
            t = finalize(r - 1, prev_cand, inter_up, inter)
            if t is None:
                continue
            push_cols(prev_cand[0], 1)
            if cols_ok(n - r):                       # 剩下 r..n-1 行
                new_cov = covered_by(t) - covered
                covered.update(new_cov)
                try:
                    dfs(r + 1, mask, cand, inter, tents + t)
                finally:
                    covered.difference_update(new_cov)
            push_cols(prev_cand[0], -1)

    dfs(0, 0, None, 0, [])
    return solutions


# ---------------------------------------------------------------- 关卡生成
#
# 「唯一解」的口径：大帐篷 / 单帐篷各要几顶不显示给玩家，所以唯一解必须按
# **玩家看得见的约束**来验证。否则玩家可能摆出一个行列全对、树都安顿好、
# 也没挨着、却不通关的「另一个解」，而界面上又看不出哪里错了 —— 那才是真·卡死。


def _try_layout(n, n_tents, rng):
    """先摆帐篷（互不相邻），再给每顶帐篷配一棵相邻的树。失败返回 None。

    大帐篷 / 单帐篷的比例随机 —— 这是隐藏信息，生成器每轮换一组试试。
    """
    occ = {}
    tents = []
    blocked = set()

    def block(cell):
        for dr in (-1, 0, 1):
            for dc in (-1, 0, 1):
                q = (cell[0] + dr, cell[1] + dc)
                if in_grid(q[0], q[1], n) and q not in occ:
                    blocked.add(q)

    n_big = rng.randint(0, n_tents // 3)
    n_small = n_tents - n_big

    for _ in range(n_big):                                # 大帐篷占地大，先摆
        cands = []
        for r in range(n):
            for c in range(n):
                for dr, dc in ((0, 1), (1, 0)):
                    a, b = (r, c), (r + dr, c + dc)
                    if not in_grid(b[0], b[1], n):
                        continue
                    if a in occ or b in occ or a in blocked or b in blocked:
                        continue
                    cands.append((a, b))
        if not cands:
            return None
        a, b = rng.choice(cands)
        tid = len(tents)
        tents.append(((a, b), "big"))
        occ[a] = occ[b] = tid
        block(a)
        block(b)

    for _ in range(n_small):                              # 单帐篷
        cands = [(r, c) for r in range(n) for c in range(n)
                 if (r, c) not in occ and (r, c) not in blocked]
        if not cands:
            return None
        a = rng.choice(cands)
        tid = len(tents)
        tents.append(((a,), "small"))
        occ[a] = tid
        block(a)

    # 每顶帐篷配一棵相邻的树：优先挑「只挨着这一顶帐篷」的格子，减少歧义
    trees = set()
    for cells, _kind in tents:
        cands = []
        for cell in cells:
            for dr, dc in DIRS:
                q = (cell[0] + dr, cell[1] + dc)
                if not in_grid(q[0], q[1], n) or q in occ or q in trees:
                    continue
                near = {occ[x] for x in ((q[0] + a, q[1] + b)
                                         for a in (-1, 0, 1) for b in (-1, 0, 1)) if x in occ}
                cands.append((len(near), q))
        if not cands:
            return None
        lo = min(a for a, _q in cands)
        trees.add(rng.choice([q for a, q in cands if a == lo]))

    if len(trees) != len(tents):
        return None
    return tents, trees


def _nice_hints(n, row_hints, col_hints):
    """题面美观度：别让整行整列空着，也别让提示过分集中。"""
    cap = (n + 1) // 2 + 2
    for hints in (row_hints, col_hints):
        if max(hints) > cap:
            return False
        if hints.count(0) > max(2, n // 3):
            return False
    return True


def make_puzzle_gen(n, n_tents, rng, require_unique=True, tries=400, deadline=None):
    """可分步推进的关卡生成器 —— 每 yield 一次表示推进了一次候选尝试。

    yield (已尝试次数, 总次数)；结束时 return (puzzle_or_None, unique)。
    unique=False 表示没筛出唯一解，只给了个近似题面。
    """
    fallback = nice_fallback = None
    for i in range(tries):
        if deadline is not None and time.perf_counter() > deadline:
            break
        layout = _try_layout(n, n_tents, rng)
        if layout is None:
            yield i + 1, tries
            continue
        tents, trees = layout
        row_hints = [0] * n
        col_hints = [0] * n
        for cells, _k in tents:
            for r, c in cells:
                row_hints[r] += 1
                col_hints[c] += 1
        p = Puzzle(n, trees, row_hints, col_hints, tents)
        nice = _nice_hints(n, row_hints, col_hints)
        if not require_unique:
            return (p if nice else (nice_fallback or p)), False
        # 唯一解按「玩家看得见的约束」判定；单次求解限时，超时就换一组布局
        # 单次求解的时间预算随尝试次数放宽：前几次要求「快」，
        # 卡住就换布局；实在找不到再允许一次搜索多跑一会儿。
        lim = 0.4 if i < 8 else (1.2 if i < 40 else 2.5)
        budget = time.perf_counter() + lim
        if deadline is not None:
            budget = min(budget, deadline)
        try:
            n_sol = len(solve(p, limit=2, deadline=budget))
        except _SolveTimeout:
            yield i + 1, tries
            continue
        if n_sol == 1:
            if nice:
                return p, True
            if nice_fallback is None:
                nice_fallback = p
        if fallback is None:
            fallback = p
        yield i + 1, tries
    return (nice_fallback or fallback), (nice_fallback is not None)


def make_puzzle(n, n_tents, rng, require_unique=True, tries=400, deadline=None):
    """一次性生成（测试 / 非交互场景用）。"""
    gen = make_puzzle_gen(n, n_tents, rng, require_unique, tries, deadline)
    try:
        while True:
            next(gen)
    except StopIteration as e:
        return e.value[0]


def max_trees(n):
    """边长 n 的棋盘，理论上最多能放几棵树（帐篷互不相邻，含斜角）。"""
    per_row = (n + 1) // 2
    return per_row * per_row


def suggest_trees(n):
    """给一个边长推荐一个树数（自定义面板打开时的默认值）。"""
    table = {5: 6, 7: 9, 8: 12, 9: 15}
    if n in table:
        return table[n]
    return clamp(round(n * 1.6), 3, max_trees(n))


# ---------------------------------------------------------------- 绘制


def draw_tree(surf, rect, satisfied=False, show_dots=True):
    """画一棵树。右下角小圆点：绿 = 旁边已有帐篷，灰 = 还没有。"""
    x, y, w, h = rect
    cx = x + w / 2
    base = y + h * 0.88
    tw = max(2.0, w * 0.13)
    pygame.draw.rect(surf, C_TRUNK, (cx - tw / 2, base - h * 0.30, tw, h * 0.30))
    for i, (rw, rh, col) in enumerate(((0.42, 0.34, C_TREE), (0.32, 0.34, C_TREE_DARK))):
        top = base - h * (0.26 + 0.26 * (1 - i))
        pygame.draw.polygon(surf, col, [(cx, top - h * rh * 0.9),
                                        (cx - w * rw, top + h * rh * 0.1),
                                        (cx + w * rw, top + h * rh * 0.1)])
    pygame.draw.polygon(surf, C_TREE, [(cx, base - h * 0.72),
                                       (cx - w * 0.32, base - h * 0.26),
                                       (cx + w * 0.32, base - h * 0.26)])
    if show_dots:
        dr = max(2.0, w * 0.06)
        px, py = x + w - dr * 1.7, y + h - dr * 1.7
        pygame.draw.circle(surf, C_OK if satisfied else (150, 145, 130), (px, py), dr)
        pygame.draw.circle(surf, (255, 255, 255), (px, py), dr, 1)


def draw_tent(surf, rect, kind="small", ghost=False, invalid=False):
    """画一顶帐篷。rect 是整顶帐篷占据的区域（大帐篷为 2 格）。"""
    x, y, w, h = rect
    cx = x + w / 2
    pad = min(w, h) * 0.10
    base = y + h - pad * 1.5
    edge = C_BAD if invalid else (C_TENT_EDGE if not ghost else (200, 160, 100))
    door = C_TENT_DOOR if not ghost else (190, 160, 130)
    apex = (cx, y + pad)
    lw = max(1, int(min(w, h) * 0.035))

    pygame.draw.ellipse(surf, C_SHADOW, (x + w * 0.18, base - h * 0.04, w * 0.64, h * 0.09))
    pygame.draw.polygon(surf, C_TENT, [apex, (x + pad, base), (x + w - pad, base)])
    pygame.draw.polygon(surf, edge, [apex, (x + pad, base), (x + w - pad, base)], lw)

    if kind == "big" and w > h:          # 横放大帐篷：两个门
        for fx in (0.30, 0.70):
            px = x + w * fx
            pygame.draw.polygon(surf, door, [(px, base - h * 0.30),
                                             (px - w * 0.09, base),
                                             (px + w * 0.09, base)])
    else:                                 # 单帐篷 / 竖放大帐篷：一个门
        dw = w * (0.22 if kind == "small" else 0.30)
        pygame.draw.polygon(surf, door, [(cx, base - h * (0.30 if kind == "small" else 0.22)),
                                         (cx - dw, base), (cx + dw, base)])

    if kind == "big":
        # 只有一个屋脊顶点 + 一面小旗，强调是「一顶」连体的
        r = max(2.0, min(w, h) * 0.035)
        pygame.draw.circle(surf, C_TENT_EDGE, apex, r + 1)
    pygame.draw.line(surf, edge, apex, (cx, y + pad * 0.35), lw)
    pygame.draw.circle(surf, (214, 90, 70), (cx, y + pad * 0.30), max(1.5, min(w, h) * 0.035))


def draw_cross(surf, rect, color=(196, 96, 80)):
    x, y, w, h = rect
    pad = w * 0.32
    lw = max(2, int(w * 0.075))
    pygame.draw.line(surf, color, (x + pad, y + pad), (x + w - pad, y + h - pad), lw)
    pygame.draw.line(surf, color, (x + w - pad, y + pad), (x + pad, y + h - pad), lw)


def round_rect(surf, rect, color, radius=10, width=0, border=None):
    pygame.draw.rect(surf, color, rect, width, border_radius=radius)
    if border:
        pygame.draw.rect(surf, border, rect, max(1, int(radius / 6) or 1), border_radius=radius)


def overlay(surf, alpha=195):
    ov = pygame.Surface((WIN_W, WIN_H), pygame.SRCALPHA)
    ov.fill((30, 28, 24, alpha))
    surf.blit(ov, (0, 0))


# ---------------------------------------------------------------- 游戏


class Game:
    def __init__(self, screen):
        self.screen = screen
        self.diff = 1
        self.custom_params = (8, suggest_trees(8))
        self.show_rules = False
        self.show_custom = False
        self.show_assist = True
        self.puzzle = None
        self.tents = {}        # tid -> {'cells': tuple, 'kind': str}
        self.occ = {}          # cell -> tid
        self.marks = set()     # ✕ 草地标记
        self.next_tid = 0
        self.hinted = set()
        self.start_ms = 0
        self.win_ms = 0
        self.message = ""
        self.message_ms = 0
        self.buttons = []
        self.custom_buttons = []
        self.drag = None
        self.gen = None        # 生成任务：{'iter','done','total','n','trees','t0','unique'}
        self.gen_retried = False
        self._prev_diff = 1    # 打开自定义面板前的档位，取消时回退用
        self._made_params = None   # 当前棋盘实际用的 (边长, 树数)
        self.start_generation()

    # ---------- 参数 ----------

    def params(self):
        """当前难度对应的 (边长, 树数)。"""
        if self.diff == CUSTOM:
            return self.custom_params
        _name, n, t = DIFFICULTIES[self.diff]
        return n, t

    def diff_name(self):
        if self.diff == CUSTOM:
            n, t = self.custom_params
            return "自定义 %d×%d" % (n, n)
        return DIFFICULTIES[self.diff][0]

    # ---------- 生成（分步推进，不卡窗口） ----------

    def start_generation(self, require_unique=True, tries=400, timeout=20.0):
        n, t = self.params()
        self.gen = {
            "iter": make_puzzle_gen(n, t, random.Random(), require_unique, tries,
                                    deadline=time.perf_counter() + timeout),
            "done": 0, "total": tries, "n": n, "trees": t,
            "t0": time.perf_counter(), "unique": require_unique,
        }
        self.gen_retried = (not require_unique)
        self.drag = None
        self.show_custom = False

    def step_generation(self, budget_ms=45):
        """每帧推进一小步 —— 保证 window 事件照常处理、进度条照常刷新。"""
        if self.gen is None:
            return
        t0 = time.perf_counter()
        it = self.gen["iter"]
        while True:
            try:
                done, total = next(it)
            except StopIteration as e:
                puzzle, unique = e.value
                self.finish_generation(puzzle, unique)
                return
            self.gen["done"], self.gen["total"] = done, total
            if (time.perf_counter() - t0) * 1000 >= budget_ms:
                return

    def finish_generation(self, puzzle, unique):
        n = self.gen["n"]
        trees = self.gen["trees"]
        elapsed = time.perf_counter() - self.gen["t0"]
        self.gen = None
        if puzzle is None:
            if not self.gen_retried:
                self.gen_retried = True     # 唯一解太难找，退而求其次
                self.start_generation(require_unique=False, tries=200, timeout=10.0)
                return
            self.say("这个尺寸/树数生成不出来，试试少几棵树")
            return
        self.puzzle = puzzle
        self._made_params = (n, trees)
        self.tents, self.occ, self.marks = {}, {}, set()
        self.next_tid = 0
        self.hinted = set()
        self.start_ms = pygame.time.get_ticks()
        self.win_ms = 0
        self.drag = None
        msg = "新关卡 %d×%d，%d 棵树（%.1fs）" % (n, n, trees, elapsed)
        if not unique:
            msg += " —— 没筛出唯一解，可能有多解"
        self.say(msg)

    def cancel_generation(self):
        if self.gen is None:
            return
        self.gen = None
        if self.puzzle is None:
            self.diff = 0
            self.start_generation()
        else:
            self.say("已取消生成")

    # ---------- 关卡 ----------

    def new_puzzle(self):
        self.gen_retried = False
        self.start_generation()

    def reset(self):
        self.tents, self.occ, self.marks = {}, {}, set()
        self.next_tid = 0
        self.hinted = set()
        self.win_ms = 0
        self.start_ms = pygame.time.get_ticks()
        self.drag = None
        self.say("已重置本关")

    def say(self, msg):
        self.message = msg
        self.message_ms = pygame.time.get_ticks()

    # ---------- 状态 ----------

    def tent_list(self):
        return [(t["cells"], t["kind"]) for t in self.tents.values()]

    def used_cells(self):
        return sum(len(c) for c, _k in self.tent_list())

    def conflicts(self):
        return tent_conflicts(self.tent_list())

    def orphans(self):
        """没有挨着任何树的帐篷 tid 集合。"""
        out = set()
        for tid, t in self.tents.items():
            ok = False
            for cell in t["cells"]:
                for dr, dc in DIRS:
                    if (cell[0] + dr, cell[1] + dc) in self.puzzle.trees:
                        ok = True
                        break
                if ok:
                    break
            if not ok:
                out.add(tid)
        return out

    def lonely(self):
        return lonely_trees(self.tent_list(), self.puzzle.trees)

    def row_count(self, r):
        return sum(1 for c in range(self.puzzle.n) if (r, c) in self.occ)

    def col_count(self, c):
        return sum(1 for r in range(self.puzzle.n) if (r, c) in self.occ)

    def tree_ok(self, pos):
        r, c = pos
        return any((r + dr, c + dc) in self.occ for dr, dc in DIRS)

    # ---------- 放置 / 移除 ----------

    def can_place(self, cells):
        for cell in cells:
            if cell in self.puzzle.trees or cell in self.occ:
                return False
        return True

    def place(self, cells, kind):
        if not self.can_place(cells):
            return False
        tid = self.next_tid
        self.next_tid += 1
        self.tents[tid] = {"cells": tuple(cells), "kind": kind}
        for cell in cells:
            self.occ[cell] = tid
            self.marks.discard(cell)
        self.check_win()
        return True

    def remove_tent_at(self, cell):
        tid = self.occ.get(cell)
        if tid is None:
            return False
        for c in self.tents[tid]["cells"]:
            self.occ.pop(c, None)
            self.hinted.discard(c)
        self.tents.pop(tid)
        self.win_ms = 0
        return True

    def clear_cell(self, cell):
        self.marks.discard(cell)
        if cell in self.occ:
            self.remove_tent_at(cell)

    def click_cell(self, cell):
        """左键单击（没拖动）：空 → 单帐篷 → ✕草地 → 空"""
        if cell in self.puzzle.trees:
            return
        tid = self.occ.get(cell)
        if tid is not None:
            was_small = self.tents[tid]["kind"] == "small"
            self.remove_tent_at(cell)          # 大帐篷整顶撤掉
            if was_small:
                self.marks.add(cell)
            return
        if cell in self.marks:
            self.marks.discard(cell)
            return
        self.place((cell,), "small")

    def check_win(self):
        if self.win_ms:
            return
        if validate(self.puzzle, self.tent_list()):
            self.win_ms = pygame.time.get_ticks()
            self.message = "通关！"
            self.message_ms = self.win_ms

    # ---------- 拖动放置大帐篷 ----------

    def drag_dir(self, start_px, cur_px, cell):
        dx, dy = cur_px[0] - start_px[0], cur_px[1] - start_px[1]
        thr = cell * 0.32
        if max(abs(dx), abs(dy)) < thr:
            return None
        # 斜着拖时自动吸附到更接近的方向
        if abs(dx) >= abs(dy):
            return (0, 1 if dx > 0 else -1)
        return (1 if dy > 0 else -1, 0)

    def drag_cells(self, start, d):
        if d is None:
            return None
        end = (start[0] + d[0], start[1] + d[1])
        if not in_grid(end[0], end[1], self.puzzle.n):
            return None
        return (start, end)

    # ---------- 提示 / 揭晓 ----------

    def hint(self):
        sols = solve(self.puzzle, limit=1)
        if not sols:
            self.say("这关好像没有解……换一关吧")
            return
        sol = set(sols[0])
        cur = set(self.tent_list())
        wrong = [t for t in cur if t not in sol]
        if wrong:
            self.remove_tent_at(wrong[0][0][0])
            self.say("这里不该放帐篷（已撤掉）")
        else:
            missing = [t for t in sols[0] if t not in cur]
            if not missing:
                self.say("已经全对啦")
                return
            cells, kind = missing[0]
            self.place(cells, kind)
            self.hinted.update(cells)
            self.say("提示：这里放一顶%s帐篷" % ("大" if kind == "big" else "单"))
        self.check_win()

    def reveal(self):
        sols = solve(self.puzzle, limit=1)
        if not sols:
            self.say("这关没有解，换一关吧")
            return
        self.tents, self.occ, self.marks = {}, {}, set()
        self.next_tid = 0
        self.hinted = set()
        for cells, kind in sols[0]:
            self.place(cells, kind)
            self.hinted.update(cells)
        self.say("已揭晓答案 —— 按 N 换一关")
        self.check_win()

    def set_diff(self, i):
        i = i % (len(DIFFICULTIES) + 1)
        if i == CUSTOM:
            self._prev_diff = self.diff
            self.diff = CUSTOM
            self.show_custom = True          # 选中自定义就直接打开设置面板
            return
        self.diff = i
        self.new_puzzle()

    def close_custom(self):
        """关闭自定义面板；如果只是打开看看没生成，就退回原来的档位。"""
        self.show_custom = False
        if self.diff == CUSTOM and self._made_params != self.custom_params:
            self.diff = self._prev_diff

    # ---------- 布局 ----------

    def layout(self):
        n = self.puzzle.n
        left_w = WIN_W - 336 - 24 - 34
        rows = 3                              # 底部三排按钮
        max_h = WIN_H - 100 - 64 - rows * 44
        cell = min(76, left_w // (n + 1), max_h // (n + 1))
        cell = max(cell, 30)
        board = cell * (n + 1)
        x0 = 34 + (left_w - board) // 2
        y0 = 100 + (max_h - board) // 2
        return cell, x0, y0

    def cell_at(self, mx, my):
        n = self.puzzle.n
        cell, x0, y0 = self.layout()
        bx, by = mx - x0 - cell, my - y0 - cell
        if bx < 0 or by < 0:
            return None
        r, c = int(by // cell), int(bx // cell)
        return (r, c) if 0 <= r < n and 0 <= c < n else None

    def cell_rect(self, cell):
        cell_px, x0, y0 = self.layout()
        return (x0 + cell_px + cell[1] * cell_px,
                y0 + cell_px + cell[0] * cell_px,
                cell_px, cell_px)

    def tent_rect(self, cells):
        rs = [c[0] for c in cells]
        cs = [c[1] for c in cells]
        a = self.cell_rect((min(rs), min(cs)))
        b = self.cell_rect((max(rs), max(cs)))
        return (a[0], a[1], b[0] + b[2] - a[0], b[1] + b[3] - a[1])

    # ---------- 绘制 ----------

    def draw(self):
        s = self.screen
        s.fill(C_BG)
        if self.puzzle is None:
            self.draw_header()
            self.draw_sidebar()
        else:
            self.draw_header()
            self.draw_board()
            self.draw_buttons()
            self.draw_sidebar()
        if self.show_custom:
            self.draw_custom_overlay()
        elif self.show_rules:
            self.draw_rules_overlay()
        elif self.gen is not None:
            self.draw_progress_overlay()
        pygame.display.flip()

    def draw_header(self):
        s = self.screen
        text(s, "露营达人 · 帐篷与树", 30, C_TEXT, (34, 38), bold=True, anchor="midleft")
        text(s, "给每棵树安排帐篷，同时让每行每列的数字都对上", 15, C_TEXT_DIM,
             (34, 66), anchor="midleft")

        if self.puzzle is None:
            return
        p = self.puzzle
        # 只给「帐篷占用的格子总数」，这个数本来就写在行列提示里
        need, cur = p.cell_budget, self.used_cells()
        col = C_OK if cur == need else (C_BAD if cur > need else C_TEXT)
        x = 34
        x += text(s, "帐篷格 %d / %d" % (cur, need), 19, col, (x, 90), bold=True,
                  anchor="midleft").width + 26

        ok_trees = sum(1 for t in p.trees if self.tree_ok(t))
        x += text(s, "已安顿的树 %d / %d" % (ok_trees, len(p.trees)), 17,
                  C_OK if ok_trees == len(p.trees) else C_TEXT_DIM,
                  (x, 90), anchor="midleft").width + 26

        ms = (self.win_ms or pygame.time.get_ticks()) - self.start_ms
        x += text(s, "用时 %02d:%02d" % (ms // 60000, ms // 1000 % 60), 17, C_TEXT_DIM,
                  (x, 90), anchor="midleft").width + 26

        text(s, self.diff_name(), 17, C_TREE, (x, 90), anchor="midleft", bold=True)

        # 通关横幅：右上角，不遮挡棋盘
        if self.win_ms:
            wms = self.win_ms - self.start_ms
            banner = "✓ 通关！用时 %02d:%02d　按 N 再来一关" % (wms // 60000, wms // 1000 % 60)
            bw = font(18, True).size(banner)[0] + 34
            bx = WIN_W - 336 - 24 - bw
            round_rect(s, (bx, 24, bw, 34), C_OK_SOFT, 17, border=C_OK)
            text(s, banner, 18, C_OK, (bx + bw / 2, 41), bold=True)
        elif self.message and pygame.time.get_ticks() - self.message_ms < 4500:
            text(s, self.message, 16, C_HINT if "提示" in self.message else C_TEXT_DIM,
                 (WIN_W - 336 - 24, 41), anchor="midright")

    def draw_board(self):
        s = self.screen
        p = self.puzzle
        n = p.n
        cell, x0, y0 = self.layout()
        bad = self.conflicts()
        won = bool(self.win_ms)
        orph = self.orphans()

        round_rect(s, (x0 + cell - 4, y0 + cell - 4, n * cell + 8, n * cell + 8), (255, 255, 255), 12)
        for c in range(n):
            self.draw_hint(x0 + cell + c * cell, y0, cell, self.col_count(c), p.col_hints[c])
        for r in range(n):
            self.draw_hint(x0, y0 + cell + r * cell, cell, self.row_count(r), p.row_hints[r])

        for r in range(n):
            for c in range(n):
                rect = (x0 + cell + c * cell, y0 + cell + r * cell, cell, cell)
                pygame.draw.rect(s, C_GRASS_A if (r + c) % 2 == 0 else C_GRASS_B, rect)
                pygame.draw.rect(s, (255, 255, 255), rect, 1)

        # 网格线先画，好让跨格的大帐篷盖在上面、不出现裂缝
        for i in range(n + 1):
            pygame.draw.line(s, C_LINE, (x0 + cell, y0 + cell + i * cell),
                             (x0 + cell + n * cell, y0 + cell + i * cell), 1)
            pygame.draw.line(s, C_LINE, (x0 + cell + i * cell, y0 + cell),
                             (x0 + cell + i * cell, y0 + cell + n * cell), 1)

        for r in range(n):
            for c in range(n):
                rect = (x0 + cell + c * cell, y0 + cell + r * cell, cell, cell)
                if (r, c) in p.trees:
                    draw_tree(s, rect, self.tree_ok((r, c)), self.show_assist)
                elif (r, c) in self.marks:
                    draw_cross(s, rect)

        # 帐篷画在网格线之上（大帐篷跨格）
        for tid, t in self.tents.items():
            rect = self.tent_rect(t["cells"])
            draw_tent(s, rect, t["kind"])
            if tid in orph:                       # 这条帐篷没挨着任何树
                pygame.draw.rect(s, C_BAD, rect, 3, border_radius=8)
            elif won:                             # 通关：绿色描边
                pygame.draw.rect(s, C_OK, rect, 3, border_radius=8)

        # 拖动预览
        if self.drag:
            cells = self.drag_cells(self.drag["start"], self.drag["dir"])
            if cells:
                rect = self.tent_rect(cells)
                ok = self.can_place(cells)
                draw_tent(s, rect, "big", ghost=True, invalid=not ok)
                pygame.draw.rect(s, C_OK if ok else C_BAD, rect, 3, border_radius=6)
            else:
                pygame.draw.rect(s, C_HINT, self.cell_rect(self.drag["start"]), 3, border_radius=6)

        for r in range(n):
            for c in range(n):
                x = x0 + cell + c * cell
                y = y0 + cell + r * cell
                if (r, c) in bad:
                    ov = pygame.Surface((cell, cell), pygame.SRCALPHA)
                    ov.fill((220, 70, 60, 90))
                    s.blit(ov, (x, y))
                    pygame.draw.rect(s, C_BAD, (x, y, cell, cell), 3)
                if (r, c) in self.hinted:
                    pygame.draw.rect(s, C_HINT, (x + 3, y + 3, cell - 6, cell - 6), 3, border_radius=6)

        if not won and self.gen is None and not self.show_rules and not self.drag:
            hp = self.cell_at(*pygame.mouse.get_pos())
            if hp and hp not in p.trees:
                hx = x0 + cell + hp[1] * cell
                hy = y0 + cell + hp[0] * cell
                pygame.draw.rect(s, (255, 255, 255), (hx + 2, hy + 2, cell - 4, cell - 4), 2,
                                 border_radius=4)

        # 通关：棋盘绿色外框（不遮挡棋盘内容）
        if won:
            pygame.draw.rect(s, C_OK, (x0 + cell - 10, y0 + cell - 10,
                                       n * cell + 20, n * cell + 20), 4, border_radius=16)

    def draw_hint(self, x, y, cell, cur, target):
        s = self.screen
        col = C_OK if cur == target else (C_BAD if cur > target else C_TEXT)
        rect = (x, y, cell, cell)
        pygame.draw.rect(s, C_GRASS_C if cur != target else (203, 232, 176), rect)
        pygame.draw.rect(s, C_LINE, rect, 1)
        text(s, "%d/%d" % (cur, target), int(cell * 0.34), col, (x + cell / 2, y + cell / 2),
             bold=True)

    # ---------- 按钮 ----------

    def draw_buttons(self):
        s = self.screen
        n = self.puzzle.n
        cell, x0, y0 = self.layout()
        by = y0 + cell * (n + 1) + 14
        items = [("新关卡  N", "new"), ("重置  R", "reset"), ("提示  H", "hint"),
                 ("揭晓答案  A", "reveal"), ("完整规则  Tab", "rules"),
                 ("难度：" + self.diff_name() + "   D", "diff"),
                 ("自定义棋盘  C", "custom")]
        self.buttons = []
        bw = (WIN_W - 336 - 24 - 34 - 20) // 3
        mx, my = pygame.mouse.get_pos()
        for i, (label, key) in enumerate(items):
            row, col = divmod(i, 3)
            rect = (34 + col * (bw + 10), by + row * 44, bw, 36)
            inside = rect[0] <= mx <= rect[0] + bw and rect[1] <= my <= rect[1] + 36
            hot = (key == "new" and self.win_ms) or (key == "custom" and self.diff == CUSTOM)
            bg = C_OK_SOFT if hot else ((255, 255, 255) if inside else (250, 246, 236))
            round_rect(s, rect, bg, 10, border=(C_OK if hot else C_LINE))
            text(s, label, 16, C_OK if hot else C_TEXT, (rect[0] + bw / 2, rect[1] + 18))
            self.buttons.append((rect, key))

    def wrap(self, s_, size, x, y, maxw, color):
        f = font(size)
        line = ""
        yy = y
        for ch in s_:
            if f.size(line + ch)[0] > maxw:
                self.screen.blit(f.render(line, True, color), (x, yy))
                yy += size + 6
                line = ch
            else:
                line += ch
        if line:
            self.screen.blit(f.render(line, True, color), (x, yy))
            yy += size + 6
        return yy

    def draw_sidebar(self):
        s = self.screen
        px, py, pw = WIN_W - 336, 104, 312
        round_rect(s, (px, py, pw, WIN_H - py - 30), C_PANEL, 14, border=(226, 220, 205))
        text(s, "怎么玩", 22, C_TEXT, (px + pw / 2, py + 28), bold=True)

        y = py + 52
        rules = [
            ("1", "每棵树都要挨着帐篷：只在正上 / 正下 / 正左 / 正右，斜角不算。"),
            ("2", "每顶帐篷也要挨着至少一棵树，不能丢在荒地上（会标红框）。"),
            ("3", "帐篷之间不能挨着：上下、左右、斜角都不行。同一顶大帐篷自己的两格除外。"),
            ("4", "边缘的数字 = 这一行 / 这一列被帐篷占用的格子数，多一格少一格都不行。"),
        ]
        for num, desc in rules:
            pygame.draw.circle(s, C_TREE, (px + 24, y + 8), 12)
            text(s, num, 14, (255, 255, 255), (px + 24, y + 8), bold=True)
            y = self.wrap(desc, 13, px + 44, y, pw - 66, C_TEXT) + 8

        y += 4
        pygame.draw.line(s, (232, 226, 212), (px + 18, y), (px + pw - 18, y), 1)
        y += 16
        text(s, "图例", 16, C_TEXT, (px + 24, y + 8), anchor="midleft")
        y += 24
        size = 34
        legend = [("tree", "树：都要配到帐篷"), ("tent", "单帐篷（占 1 格）"),
                  ("big", "大帐篷（占 2 格）"), ("grass", "草地 ✕（确定没有）")]
        for kind, desc in legend:
            box = (px + 24, y, size * (2 if kind == "big" else 1), size)
            pygame.draw.rect(s, C_GRASS_A, box)
            pygame.draw.rect(s, C_LINE, box, 1)
            if kind == "tree":
                draw_tree(s, (box[0], box[1], size, size), True, show_dots=False)
            elif kind == "tent":
                draw_tent(s, box, "small")
            elif kind == "big":
                draw_tent(s, box, "big")
            else:
                draw_cross(s, (box[0], box[1], size, size))
            text(s, desc, 13, C_TEXT, (px + 24 + box[2] + 12, y + size / 2), anchor="midleft")
            y += size + 9

        y += 6
        pygame.draw.line(s, (232, 226, 212), (px + 18, y), (px + pw - 18, y), 1)
        y += 14
        text(s, "操作", 16, C_TEXT, (px + 24, y + 8), anchor="midleft")
        y += 24
        ops = ["左键点一下：空 → 单帐篷 → ✕ → 空",
               "左键拖一下：朝任意方向拖 = 放大帐篷",
               "右键：清空（大帐篷整顶撤掉）",
               "N 新关卡　R 重置　H 提示　A 揭晓",
               "D 换难度　C 自定义　T 辅助点　Tab 规则"]
        for o in ops:
            text(s, o, 13, C_TEXT_DIM, (px + 24, y + 7), anchor="midleft")
            y += 19

        y += 6
        if self.puzzle is None:
            msg, c = "正在生成棋盘…", C_TEXT_DIM
        else:
            nb, no = len(self.conflicts()), len(self.orphans())
            nl = len(self.lonely())
            if self.win_ms:
                msg, c = "全部规则都满足，通关！", C_OK
            elif nb:
                msg, c = "有 %d 格帐篷挨在一起了" % nb, C_BAD
            elif no:
                msg, c = "有 %d 顶帐篷没挨着任何树" % no, C_BAD
            elif nl:
                msg, c = "还有 %d 棵树没挨到帐篷" % nl, C_TEXT_DIM
            elif not self.show_assist:
                msg, c = "按 T 打开树上的辅助圆点", C_TEXT_DIM
            else:
                msg, c = "树右下角小点 = 旁边有没有帐篷", C_TEXT_DIM
        self.wrap(msg, 13, px + 24, y + 2, pw - 46, c)
        y += 22

        text(s, "要几顶大帐篷不显示，但推得出来：", 13, C_TEXT_DIM,
             (px + 24, y + 8), anchor="midleft")
        text(s, "大帐篷数 = 行列数字之和 − 树的棵数", 13, C_TREE,
             (px + 24, y + 27), anchor="midleft", bold=True)
        self._sb_bottom = y + 42

    # ---------- 覆盖层 ----------

    def draw_progress_overlay(self):
        """生成中的进度面板 —— 大棋盘可能要跑几秒，这里不能干等着。"""
        s = self.screen
        overlay(s, 170)
        w, h = 460, 230
        x, y = (WIN_W - w) // 2, (WIN_H - h) // 2
        round_rect(s, (x, y, w, h), C_PANEL, 18)
        g = self.gen
        text(s, "正在生成 %d×%d（%d 棵树）" % (g["n"], g["n"], g["trees"]), 22, C_TEXT,
             (x + w / 2, y + 44), bold=True)

        bx, by, bw, bh = x + 40, y + 78, w - 80, 22
        round_rect(s, (bx, by, bw, bh), (232, 226, 212), 11)
        frac = (g["done"] / g["total"]) if g["total"] else 0.0
        frac = clamp(frac, 0.0, 1.0)
        if frac > 0:
            round_rect(s, (bx, by, int(bw * frac), bh), C_OK, 11)
        text(s, "%d / %d" % (g["done"], g["total"]), 13, C_TEXT_DIM,
             (bx + bw / 2, by + bh / 2))

        elapsed = time.perf_counter() - g["t0"]
        text(s, "已用 %.1f 秒　棋盘越大越慢，最长 20 秒" % elapsed, 14, C_TEXT_DIM,
             (x + w / 2, y + 124))
        text(s, "每找到一组布局就验证一次唯一解", 13, C_TEXT_DIM, (x + w / 2, y + 150))

        # 取消按钮
        cw, ch = 120, 34
        crect = (x + (w - cw) // 2, y + h - 56, cw, ch)
        mx, my = pygame.mouse.get_pos()
        inside = crect[0] <= mx <= crect[0] + cw and crect[1] <= my <= crect[1] + ch
        round_rect(s, crect, (255, 255, 255) if inside else (250, 246, 236), 10, border=C_LINE)
        text(s, "取消  Esc", 16, C_TEXT, (crect[0] + cw / 2, crect[1] + ch / 2))
        self._cancel_rect = crect

    def draw_custom_overlay(self):
        """自定义棋盘：边长 + 树数。"""
        s = self.screen
        overlay(s, 195)
        w, h = 520, 400
        x, y = (WIN_W - w) // 2, (WIN_H - h) // 2
        round_rect(s, (x, y, w, h), C_PANEL, 18)
        text(s, "自定义棋盘", 26, C_TEXT, (x + w / 2, y + 44), bold=True)

        n, trees = self.custom_params
        cap = max_trees(n)
        self.custom_buttons = []

        rows = [
            ("边长", "%d × %d" % (n, n), "size", n, SIZE_MIN, SIZE_MAX,
             "%d ~ %d" % (SIZE_MIN, SIZE_MAX)),
            ("树的棵数", str(trees), "trees", trees, 3, cap, "上限 %d" % cap),
        ]
        yy = y + 86
        for label, value, key, cur, lo, hi, rng_txt in rows:
            text(s, label, 18, C_TEXT, (x + 44, yy + 18), anchor="midleft", bold=True)
            text(s, rng_txt, 13, C_TEXT_DIM, (x + 44, yy + 40), anchor="midleft")
            for sign, dk in (("−", "-"), ("＋", "+")):
                bx = x + w - 210 if sign == "−" else x + w - 76
                rect = (bx, yy, 40, 36)
                dis = (dk == "-" and cur <= lo) or (dk == "+" and cur >= hi)
                mx, my = pygame.mouse.get_pos()
                inside = (not dis and rect[0] <= mx <= rect[0] + 40
                          and rect[1] <= my <= rect[1] + 36)
                bc = C_TEXT_DIM if dis else (C_OK if inside else C_TEXT)
                round_rect(s, rect, (255, 255, 255) if inside else (250, 246, 236), 10,
                           border=(226, 220, 205) if dis else C_LINE)
                text(s, sign, 20, bc, (rect[0] + 20, rect[1] + 18))
                if not dis:
                    self.custom_buttons.append((rect, key + dk))
            text(s, value, 22, C_TREE, (x + w - 137, yy + 18), bold=True)
            yy += 76

        yy += 6
        warn = (trees > cap * 0.75)
        msg = "树太密可能生成失败或退化为多解题面" if warn else "树越多越难；大帐篷数量由系统随机决定"
        text(s, msg, 13, C_BAD if warn else C_TEXT_DIM, (x + w / 2, yy))
        yy += 26
        text(s, "棋盘 ≥ 10 时生成会明显变慢，请留意进度条", 13, C_TEXT_DIM, (x + w / 2, yy))

        # 生成 / 取消
        by = y + h - 66
        for i, (label, key, accent) in enumerate(
                (("生成地图", "go", True), ("取消", "cancel", False))):
            bw2 = 150
            rect = (x + w / 2 - 160 + i * 165, by, bw2, 40)
            mx, my = pygame.mouse.get_pos()
            inside = rect[0] <= mx <= rect[0] + bw2 and rect[1] <= my <= rect[1] + 40
            bg = C_OK_SOFT if accent else ((255, 255, 255) if inside else (250, 246, 236))
            round_rect(s, rect, bg, 12, border=(C_OK if accent else C_LINE))
            text(s, label, 17, C_OK if accent else C_TEXT,
                 (rect[0] + bw2 / 2, rect[1] + 20), bold=accent)
            self.custom_buttons.append((rect, key))

    def draw_rules_overlay(self):
        s = self.screen
        overlay(s, 195)
        w, h = 740, 580
        x, y = (WIN_W - w) // 2, (WIN_H - h) // 2
        round_rect(s, (x, y, w, h), C_PANEL, 18)
        text(s, "《露营达人》规则", 28, C_TEXT, (x + w / 2, y + 44), bold=True)
        body = [
            ("两种帐篷，谁都能用",
             "单帐篷占 1 格，大帐篷占 2 格（横或竖连成一体的「一顶」）。"
             "树不分等级，两种帐篷都能配给任何一棵树。"),
            ("规则 1 · 每棵树都要挨着帐篷",
             "帐篷只能放在树的正上、正下、正左、正右；斜对角不算，隔着一格也不算。"),
            ("规则 2 · 每顶帐篷也要挨着树",
             "帐篷不能丢在荒地上 —— 一顶帐篷至少有一格要贴着某棵树，否则会标红框提醒。"),
            ("规则 3 · 帐篷和帐篷不能挨着",
             "上下、左右、斜角全部禁止，一顶帐篷放下去，它周围一圈 8 格全废 —— "
             "唯一例外是同一顶大帐篷自己的两格。"),
            ("规则 4 · 每行每列亮几盏灯，就要占几格",
             "左边和上边的数字，是这一行 / 这一列被帐篷占用的格子总数。"
             "大帐篷横放就在同一行算 2 格，竖放则在上下两行各算 1 格。"),
            ("怎么放大帐篷",
             "在空格上按下左键，朝上 / 下 / 左 / 右任意方向拖一下再松手，"
             "就会沿拖动方向放下一顶占两格的大帐篷（斜着拖会自动吸附到更接近的横或竖）。"
             "只点一下不拖，放的是单帐篷。"),
        ]
        yy = y + 84
        for title, desc in body:
            text(s, title, 18, C_TREE, (x + 40, yy), anchor="midleft", bold=True)
            yy += 25
            yy = self.wrap(desc, 15, x + 40, yy, w - 80, C_TEXT) + 11
        self._rules_bottom = yy
        text(s, "按 Tab / 点击任意处关闭", 15, C_TEXT_DIM, (x + w / 2, y + h - 26))

    # ---------- 事件 ----------

    def handle(self, ev):
        if ev.type == pygame.QUIT:
            return False
        if ev.type == pygame.KEYDOWN:
            k = ev.key
            if k == pygame.K_ESCAPE:
                if self.gen is not None:
                    self.cancel_generation()
                    return True
                if self.show_custom:
                    self.close_custom()
                    return True
                if self.show_rules:
                    self.show_rules = False
                    return True
                return False
            if self.show_rules:
                if k in (pygame.K_TAB, pygame.K_RETURN, pygame.K_SPACE):
                    self.show_rules = False
                return True
            if k == pygame.K_TAB:
                self.show_rules = True
                return True
            if self.show_custom:
                if k == pygame.K_RETURN:
                    self.do_custom("go")
                elif k == pygame.K_c:
                    self.close_custom()
                return True
            if self.gen is not None:
                return True                    # 生成中，只留 Esc 取消
            if k == pygame.K_n:
                self.new_puzzle()
            elif k == pygame.K_r:
                self.reset()
            elif k == pygame.K_h:
                self.hint()
            elif k == pygame.K_a:
                self.reveal()
            elif k == pygame.K_t:
                self.show_assist = not self.show_assist
                self.say("辅助圆点：%s" % ("开" if self.show_assist else "关"))
            elif k == pygame.K_c:
                self.show_custom = True
            elif k == pygame.K_d:
                self.set_diff(self.diff + 1)
            elif pygame.K_1 <= k <= pygame.K_9 and k - pygame.K_1 < len(DIFFICULTIES):
                self.set_diff(k - pygame.K_1)
            return True

        if ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1:
            mx, my = ev.pos
            if self.show_custom:
                for rect, key in self.custom_buttons:
                    if rect[0] <= mx <= rect[0] + rect[2] and rect[1] <= my <= rect[1] + rect[3]:
                        self.do_custom(key)
                        return True
                return True                     # 面板内点空白不穿透
            if self.gen is not None:
                r = getattr(self, "_cancel_rect", None)
                if r and r[0] <= mx <= r[0] + r[2] and r[1] <= my <= r[1] + r[3]:
                    self.cancel_generation()
                return True
            if self.show_rules:
                self.show_rules = False
                return True
            for rect, key in self.buttons:
                if rect[0] <= mx <= rect[0] + rect[2] and rect[1] <= my <= rect[1] + rect[3]:
                    self.do(key)
                    return True
            if self.puzzle is None:
                return True
            if self.win_ms:
                self.say("已通关 —— 按 N 换一关")
                return True
            start = self.cell_at(mx, my)
            if start and start not in self.puzzle.trees:
                self.drag = {"start": start, "dir": None, "px": (mx, my)}
            return True

        if ev.type == pygame.MOUSEMOTION and self.drag:
            cell, _x0, _y0 = self.layout()
            self.drag["dir"] = self.drag_dir(self.drag["px"], ev.pos, cell)
            return True

        if ev.type == pygame.MOUSEBUTTONUP and ev.button == 1 and self.drag:
            cell, _x0, _y0 = self.layout()
            d = self.drag_dir(self.drag["px"], ev.pos, cell)
            start = self.drag["start"]
            self.drag = None
            cells = self.drag_cells(start, d)
            if cells:
                if self.can_place(cells):
                    self.place(cells, "big")
                    if not any(any((x[0] + dr, x[1] + dc) in self.puzzle.trees
                                   for dr, dc in DIRS) for x in cells):
                        self.say("放下了，但这顶帐篷没挨着树")
                else:
                    self.say("这个方向放不下大帐篷")
            else:
                self.click_cell(start)
            return True

        if ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 3 and self.puzzle is not None:
            if self.gen is not None or self.show_rules or self.show_custom:
                return True
            pos = self.cell_at(*ev.pos)
            if pos and pos not in self.puzzle.trees:
                self.clear_cell(pos)
            return True
        return True

    def do_custom(self, key):
        n, trees = self.custom_params
        if key == "size-":
            n = clamp(n - 1, SIZE_MIN, SIZE_MAX)
        elif key == "size+":
            n = clamp(n + 1, SIZE_MIN, SIZE_MAX)
        elif key == "trees-":
            trees = clamp(trees - 1, 3, max_trees(n))
        elif key == "trees+":
            trees = clamp(trees + 1, 3, max_trees(n))
        elif key == "go":
            self.custom_params = (n, clamp(trees, 3, max_trees(n)))
            self.diff = CUSTOM
            self.new_puzzle()
            return
        elif key == "cancel":
            self.close_custom()
            return
        self.custom_params = (n, clamp(trees, 3, max_trees(n)))

    def do(self, key):
        if key == "new":
            self.new_puzzle()
        elif key == "reset":
            self.reset()
        elif key == "hint":
            self.hint()
        elif key == "reveal":
            self.reveal()
        elif key == "rules":
            self.show_rules = True
        elif key == "custom":
            self.show_custom = True
        elif key == "diff":
            self.set_diff(self.diff + 1)


def main():
    pygame.init()
    pygame.font.init()
    screen = pygame.display.set_mode((WIN_W, WIN_H))
    pygame.display.set_caption("露营达人 · 帐篷与树 (Tents and Trees)")
    game = Game(screen)
    clock = pygame.time.Clock()
    running = True
    while running:
        for ev in pygame.event.get():      # 窗口事件先处理，生成再推进
            running = game.handle(ev)
        game.step_generation()             # 每帧只干一小会儿，界面一直活着
        game.draw()
        clock.tick(60)
    pygame.quit()


if __name__ == "__main__":
    main()
