"""Background removal (subject cut-out) with the IS-Net general-use ONNX model, run directly via onnxruntime.

python3 cutout.py photos/x.jpg photos/x-cut.png
Model file: $CUTOUT_MODEL or ~/models/isnet.onnx
(download: https://github.com/danielgatis/rembg/releases/download/v0.0.0/isnet-general-use.onnx)
"""
import os, sys
import numpy as np
from PIL import Image

MODEL = os.environ.get("CUTOUT_MODEL", os.path.expanduser("~/models/isnet.onnx"))
_sess = None


def mask(img):
    global _sess
    import onnxruntime as ort
    _sess = _sess or ort.InferenceSession(MODEL, providers=["CPUExecutionProvider"])
    x = np.asarray(img.convert("RGB").resize((1024, 1024), Image.BILINEAR), np.float32) / 255.0 - 0.5
    pred = _sess.run(None, {_sess.get_inputs()[0].name: x.transpose(2, 0, 1)[None]})[0][0, 0]
    pred = (pred - pred.min()) / (pred.max() - pred.min() + 1e-8)
    return Image.fromarray((pred * 255).astype(np.uint8)).resize(img.size, Image.BILINEAR)


def cutout(src, out, trim=True):
    img = Image.open(src).convert("RGB")
    m = mask(img)
    rgba = img.convert("RGBA")
    rgba.putalpha(m)
    if trim:
        rgba = rgba.crop(m.point(lambda v: 255 if v > 40 else 0).getbbox())  # trim empty margins
    rgba.save(out)
    return out


if __name__ == "__main__":
    cutout(sys.argv[1], sys.argv[2])
