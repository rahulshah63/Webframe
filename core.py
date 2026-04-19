"""Cut subject with rembg, composite onto a cream square, return a <1MB JPEG."""
import io
import numpy as np
from PIL import Image
from scipy import ndimage
from rembg import remove, new_session

TARGET = 1200
PAD_RATIO = 0.82
BG_COLOR = (244, 239, 227)
ALPHA_THR = 32

_session = None


def get_session():
    global _session
    if _session is None:
        _session = new_session("isnet-general-use")
    return _session


def subject_bbox(alpha, thr=ALPHA_THR, min_frac=0.002):
    """Bbox of large connected components only — ignores stray soft-matte specks."""
    h, w = alpha.shape
    mask = alpha > thr
    if not mask.any():
        return 0, 0, w, h
    labeled, n = ndimage.label(mask)
    if n == 0:
        return 0, 0, w, h
    sizes = ndimage.sum(mask, labeled, range(1, n + 1))
    min_px = max(1, int(min_frac * h * w))
    keep = np.where(sizes >= min_px)[0] + 1
    if len(keep) == 0:
        keep = [int(np.argmax(sizes)) + 1]
    big = np.isin(labeled, keep)
    ys, xs = np.where(big)
    return int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1


def process_image(data: bytes, *, target: int = TARGET, pad_ratio: float = PAD_RATIO,
                  bg_color=BG_COLOR, max_bytes: int = 1_000_000) -> bytes:
    im = Image.open(io.BytesIO(data)).convert("RGB")
    cut = remove(im, session=get_session(), alpha_matting=True,
                 alpha_matting_foreground_threshold=240,
                 alpha_matting_background_threshold=15,
                 alpha_matting_erode_size=3)
    arr = np.array(cut)
    alpha = arr[:, :, 3]
    x0, y0, x1, y1 = subject_bbox(alpha)
    subj = cut.crop((x0, y0, x1, y1))

    sw, sh = subj.size
    canvas_px = int(round(max(sw, sh) / pad_ratio))
    canvas = Image.new("RGB", (canvas_px, canvas_px), bg_color)
    ox = (canvas_px - sw) // 2
    oy = (canvas_px - sh) // 2
    canvas.paste(subj, (ox, oy), subj)

    out = canvas.resize((target, target), Image.LANCZOS)
    buf = io.BytesIO()
    for q in (95, 92, 88, 82, 75):
        buf.seek(0); buf.truncate(0)
        out.save(buf, "JPEG", quality=q, optimize=True, progressive=True, subsampling=1)
        if buf.tell() <= max_bytes:
            break
    return buf.getvalue()
