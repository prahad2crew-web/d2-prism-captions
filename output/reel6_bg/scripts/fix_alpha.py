"""Pass 1b: fill false holes in the RVM matte (inside hair, inside the hand's finger ring),
but only where the pixel colour looks like the person, not the red/beige wall, lamp or plants."""
import sys, numpy as np, cv2, av
from skimage.morphology import reconstruction

person, prefix = sys.argv[1], sys.argv[2]
src = [f.to_ndarray(format="rgb24") for f in av.open(person).decode(video=0)]
alpha = np.load(prefix + "_alpha.npy").astype(np.float32) / 65535.0
H, W = alpha.shape[1:]
BINS = 16


def hist(pix):
    idx = (pix // (256 // BINS)).astype(np.int32)
    h = np.bincount(idx[:, 0] * BINS * BINS + idx[:, 1] * BINS + idx[:, 2], minlength=BINS ** 3).astype(np.float64)
    h = cv2.GaussianBlur(h.reshape(BINS, BINS * BINS), (3, 3), 0).ravel()  # mild smoothing across bins
    return h / h.sum() + 1e-7


out = alpha.copy()
report = []
for i, A in enumerate(alpha):
    # Border that counts as "outside": top/left/right edges + bottom 12 rows (arm gap reaches the frame bottom).
    open_border = np.zeros_like(A, bool)
    open_border[0, :] = open_border[:, 0] = open_border[:, -1] = True
    open_border[-12:, :] = True
    seed = np.where(open_border, A, 1.0)
    filled = reconstruction(seed, A, method="erosion").astype(np.float32)
    gain = filled - A
    cand = (gain > 0.08).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(cand, connectivity=8)
    if n <= 1:
        continue
    S = src[i]
    fg_h = hist(S[A > 0.98])
    bg_h = hist(S[A < 0.02])
    q = (S // (256 // BINS)).astype(np.int32)
    q = q[..., 0] * BINS * BINS + q[..., 1] * BINS + q[..., 2]
    p_fg = fg_h[q] / (fg_h[q] + bg_h[q])
    w = np.clip((p_fg - 0.35) / 0.3, 0, 1).astype(np.float32)
    keep = np.zeros_like(A, np.float32)
    for k in range(1, n):
        if st[k, cv2.CC_STAT_AREA] < 60:
            continue  # tiny gaps between hair strands are genuine
        if st[k, cv2.CC_STAT_TOP] + st[k, cv2.CC_STAT_HEIGHT] > H - 150:
            continue  # bottom strip: the real arm/torso gap shows beige wall that resembles skin
        m = lab == k
        frac = float(w[m].mean())
        if frac > 0.5:  # most of the hole looks like him -> it is a false hole
            keep[m] = 1
            x, y, ww, hh, ar = map(int, st[k])
            report.append((i, ar, x, y, round(frac, 2)))
    if keep.any():
        keep = cv2.GaussianBlur(cv2.dilate(keep, np.ones((5, 5), np.uint8)), (0, 0), 2)
        out[i] = A + gain * np.clip(keep * np.maximum(w, 0.6), 0, 1)
# Interior rule: deep inside the silhouette (>12 px from its outer edge), person-coloured pixels are opaque.
# Fixes the semi-transparent band RVM leaves inside the top of the hair.
for i, A in enumerate(alpha):
    S = src[i]
    fg_h = hist(S[A > 0.98]); bg_h = hist(S[A < 0.02])
    q = (S // (256 // BINS)).astype(np.int32)
    q = q[..., 0] * BINS * BINS + q[..., 1] * BINS + q[..., 2]
    p_fg = fg_h[q] / (fg_h[q] + bg_h[q])
    w = np.clip((p_fg - 0.35) / 0.3, 0, 1).astype(np.float32)
    env = cv2.morphologyEx((out[i] > 0.3).astype(np.uint8), cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8))
    d = cv2.distanceTransform(env, cv2.DIST_L2, 5)
    inner = np.clip((d - 12) / 8, 0, 1)
    inner[-150:] = 0  # leave the fast-moving hands / arm gap at the frame bottom to RVM
    tgt = cv2.GaussianBlur(inner * w, (0, 0), 1.5)
    before = out[i].copy()
    out[i] = np.maximum(out[i], tgt)
    ch = (out[i] - before) > 0.1
    if ch.sum() > 50:
        ys, xs = np.nonzero(ch)
        report.append(("interior", i, int(ch.sum()), int(xs.mean()), int(ys.mean())))
print("filled holes (frame, area, x, y, fg-likeness):")
for r in report:
    print(" ", r)
np.save(prefix + "_alpha_fixed.npy", (np.clip(out, 0, 1) * 65535 + 0.5).astype(np.uint16))
