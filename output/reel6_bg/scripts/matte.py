"""Pass 1: Robust Video Matting (resnet50) -> per-frame alpha + foreground, saved as .npy."""
import sys, time, numpy as np, torch, av

repo, src_path, out_prefix = sys.argv[1], sys.argv[2], sys.argv[3]
ds = float(sys.argv[4]) if len(sys.argv) > 4 else 0.4
torch.set_num_threads(4)
dev = "cuda" if torch.cuda.is_available() else "cpu"
model = torch.hub.load(repo, "resnet50", source="local").eval().to(dev)

frames = [f.to_ndarray(format="rgb24") for f in av.open(src_path).decode(video=0)]
print(src_path, len(frames), frames[0].shape, dev, flush=True)

def t(fr):
    return torch.from_numpy(fr).permute(2, 0, 1)[None].float().div(255).to(dev)

with torch.no_grad():
    # Warm up the recurrent state on the first frames so frame 0 is as stable as the rest.
    rec = [None] * 4
    for fr in frames[:12]:
        _, _, *rec = model(t(fr), *rec, downsample_ratio=ds)
    alphas, fgrs = [], []
    t0 = time.time()
    for i, fr in enumerate(frames):
        fgr, pha, *rec = model(t(fr), *rec, downsample_ratio=ds)
        alphas.append((pha[0, 0].clamp(0, 1).cpu().numpy() * 65535).astype(np.uint16))
        fgrs.append((fgr[0].permute(1, 2, 0).clamp(0, 1).cpu().numpy() * 255 + 0.5).astype(np.uint8))
        if i % 10 == 0:
            print(i, f"{time.time()-t0:.0f}s", flush=True)
np.save(out_prefix + "_alpha.npy", np.stack(alphas))
np.save(out_prefix + "_fgr.npy", np.stack(fgrs))
print("done", len(alphas))
