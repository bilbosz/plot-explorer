import numpy as np

N_POINTS = 1000
STEP = 0.5


def compute(k, x_min, x_max, n=N_POINTS):
    x_min = max(x_min, 0.0)
    if x_max <= x_min:
        return np.array([]), np.array([])
    x = np.linspace(x_min, x_max, n)
    with np.errstate(invalid="ignore"):
        y = np.sqrt(x * x + k) - x
    return x, y


def half_points_below(k, x_min, x_max, y_min, y_max):
    i_lo = max(int(np.ceil(x_min / STEP)), 0)
    i_hi = int(np.floor(x_max / STEP))
    if i_hi < i_lo:
        return np.array([]), np.array([])
    xs = np.arange(i_lo, i_hi + 1) * STEP
    fx = np.sqrt(xs * xs + k) - xs
    pts_x = []
    pts_y = []
    j_lo_base = max(int(np.ceil(y_min / STEP)), 1)
    for xi, fi in zip(xs, fx):
        j_hi = int(np.floor(min(fi, y_max) / STEP))
        if j_hi < j_lo_base:
            continue
        for j in range(j_lo_base, j_hi + 1):
            yj = j * STEP
            if not float(yj).is_integer():
                continue
            pts_x.append(xi)
            pts_y.append(yj)
    return np.array(pts_x), np.array(pts_y)


def half_points_on_curve(k, x_min, x_max, y_min, y_max):
    i_lo = max(int(np.ceil(x_min / STEP)), 0)
    i_hi = int(np.floor(x_max / STEP))
    if i_hi < i_lo:
        return np.array([]), np.array([])
    xs = np.arange(i_lo, i_hi + 1) * STEP
    s2 = xs * xs + k
    s = np.sqrt(s2)
    s_half = np.rint(s / STEP) * STEP
    on = np.isclose(s_half * s_half, s2) & (s_half >= xs)
    xs_on = xs[on]
    ys_on = s_half[on] - xs_on
    j_lo_base = max(int(np.ceil(y_min / STEP)), 1) * STEP
    j_hi_base = int(np.floor(y_max / STEP)) * STEP
    mask = (ys_on >= j_lo_base - 1e-9) & (ys_on <= j_hi_base + 1e-9)
    y_int = np.isclose(ys_on, np.rint(ys_on))
    mask &= y_int
    return xs_on[mask], ys_on[mask]


def first_n_on_curve(k, n=10):
    two_k = int(round(4 * k))
    if two_k <= 0:
        return []
    results = []
    divisors = []
    d = 1
    while d * d <= two_k:
        if two_k % d == 0:
            divisors.append(d)
            if d != two_k // d:
                divisors.append(two_k // d)
        d += 1
    for d in sorted(divisors):
        q = two_k // d
        if (q - d) % 2 != 0:
            continue
        s2 = (q + d) // 2
        x2 = (q - d) // 2
        x = x2 / 2.0
        y = (s2 - x2) / 2.0
        if x >= 0 and y >= 0.5:
            if not float(y).is_integer():
                continue
            results.append((x, y))
        if len(results) >= n:
            break
    results.sort()
    return results[:n]
