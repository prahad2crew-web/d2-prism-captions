"""Pass 2: edge despill + composite over darkened plate, export comp/alpha MP4s and a contact sheet."""
import sys, numpy as np, cv2, av

person, plate, prefix, outdir, tag = sys.argv[1:6]
PLATE_GAIN = 0.92          # darken plate ~8%
BAND_FULL, BAND_END = 8.0, 12.0  # px: full despill to 8 px inside the edge, fading out by 12 px

src = [f.to_ndarray(format="rgb24") for f in av.open(person).decode(video=0)]
plt = [f.to_ndarray(format="rgb24") for f in av.open(plate).decode(video=0)]
alpha = np.load(prefix + "_alpha.npy").astype(np.float32) / 65535.0
fgr = np.load(prefix + "_fgr.npy")
fix = prefix + "_alpha_fixed.npy"
try:
    alpha = np.load(fix).astype(np.float32) / 65535.0
    print("using fixed alpha", fix)
except FileNotFoundError:
    pass
n = len(src)
assert n == len(plt) == len(alpha) == len(fgr), (n, len(plt), len(alpha), len(fgr))


HAIR_END = 24.0  # dark (hair) pixels: despill tapers out by 24 px, since the lamp sheen sits deeper in the hair


def edge_weight(A):
    core = (A > 0.5).astype(np.uint8)
    d = cv2.distanceTransform(core, cv2.DIST_L2, 5)  # 0 outside the core, grows inward
    w = np.clip((BAND_END - d) / (BAND_END - BAND_FULL), 0, 1)
    w_hair = np.clip((HAIR_END - d) / (HAIR_END - BAND_FULL), 0, 1)
    w[A < 0.004] = 0
    w_hair[A < 0.004] = 0
    w_deep = np.clip((48.0 - d) / 24.0, 0, 1)  # used only for pixels with a pure-red spill signature
    w_deep[A < 0.004] = 0
    return w, np.dstack([w_hair, w_deep])


def despill(F, w, w_hair):
    R, G, B = F[..., 0], F[..., 1], F[..., 2]
    mx = np.maximum(G, B)
    # Skin (G clearly above B) may stay warm; neutral/blue material (hair, scrubs) gets red capped at max(G,B).
    warmth = np.clip((G - B) / np.maximum(G, 1.0), 0, 1)
    # Only reasonably bright pixels can be skin; dark edge pixels are hair/beard/scrubs and get neutralised.
    lum = 0.299 * R + 0.587 * G + 0.114 * B
    skin_ok = np.clip((lum - 50) / 40, 0, 1)
    r_lim = mx * np.clip(1.0 + 2.5 * warmth * skin_ok, 1.0, 1.9)
    g_lim = np.maximum(B * 1.08 + 2, G * skin_ok)  # removes orange/yellow lamp cast on dark hair
    R2 = np.minimum(R, r_lim)
    G2 = np.minimum(G, g_lim)
    R2 = np.minimum(R2, np.maximum(G2, B) * np.where(skin_ok > 0, np.clip(1.0 + 2.5 * warmth, 1.0, 1.9), 1.0) * skin_ok + np.maximum(G2, B) * (1 - skin_ok))
    # Hair (dark, not skin) gets the wider band; skin keeps the thin one.
    w_h, w_deep = w_hair[..., 0], w_hair[..., 1]
    # Spill signature: green almost absent relative to red (G/R < ~0.3). Skin here never goes below 0.5.
    spill_sig = np.clip((0.40 - G / np.maximum(R, 1.0)) / 0.15, 0, 1) * np.clip((90 - lum) / 30, 0, 1)
    ww = np.maximum.reduce([w, w_h * (1 - skin_ok), w_deep * spill_sig])
    # On non-skin pixels lift green to min(R2, B) so capped spill ends neutral grey, not purple (R=B>G).
    G2 = G2 + (np.maximum(G2, np.minimum(R2, B)) - G2) * (1 - skin_ok)
    out = F.copy()
    out[..., 0] = R + (R2 - R) * ww
    out[..., 1] = G + (G2 - G) * ww
    # Give back half of the luminance the spill removal took away, as neutral grey (avoids a black outline).
    lum2 = 0.299 * out[..., 0] + 0.587 * out[..., 1] + 0.114 * out[..., 2]
    scale = np.clip((0.5 * lum + 0.5 * lum2) / np.maximum(lum2, 1.0), 1.0, 2.0)
    out *= (1 + (scale - 1) * ww)[..., None]
    return out


def encoder(path):
    c = av.open(path, "w")
    s = c.add_stream("libx264", rate=30)
    s.width, s.height, s.pix_fmt = 1080, 1920, "yuv420p"
    s.options = {"crf": "16", "preset": "slow"}
    return c, s


def write(c, s, rgb):
    for p in s.encode(av.VideoFrame.from_ndarray(rgb, format="rgb24")):
        c.mux(p)


cc, cs = encoder(f"{outdir}/comp_{tag}.mp4")
ac, as_ = encoder(f"{outdir}/alpha_{tag}.mp4")
comps = []
for i in range(n):
    A = alpha[i]
    w, w_hair = edge_weight(A)
    S = src[i].astype(np.float32)
    F = S + (fgr[i].astype(np.float32) - S) * w[..., None]   # RVM's decontaminated colour only at the edge
    F = despill(F, w, w_hair)
    out = F * A[..., None] + plt[i].astype(np.float32) * PLATE_GAIN * (1 - A[..., None])
    out = np.clip(out + 0.5, 0, 255).astype(np.uint8)
    comps.append(out)
    write(cc, cs, out)
    g = np.clip(A * 255 + 0.5, 0, 255).astype(np.uint8)
    write(ac, as_, np.repeat(g[..., None], 3, 2))
for c, s in ((cc, cs), (ac, as_)):
    for p in s.encode():
        c.mux(p)
    c.close()

# Contact sheet: every 4th frame, original | alpha | composite.
cw, ch = 180, 320
cells = []
for i in range(0, n, 4):
    trip = [cv2.resize(x, (cw, ch), interpolation=cv2.INTER_AREA) for x in
            (src[i], np.repeat((alpha[i] * 255).astype(np.uint8)[..., None], 3, 2), comps[i])]
    cell = np.concatenate(trip, 1)
    cell = cv2.copyMakeBorder(cell, 26, 4, 4, 4, cv2.BORDER_CONSTANT, value=(30, 30, 30))
    cv2.putText(cell, f"{tag} frame {i}  orig | alpha | comp", (6, 19), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
    cells.append(cell)
cols = 4
while len(cells) % cols:
    cells.append(np.zeros_like(cells[0]))
rows = [np.concatenate(cells[r:r + cols], 1) for r in range(0, len(cells), cols)]
cv2.imwrite(f"{outdir}/check_{tag}.png", cv2.cvtColor(np.concatenate(rows, 0), cv2.COLOR_RGB2BGR))
print(tag, "frames", n)
