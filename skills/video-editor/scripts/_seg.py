"""Person segmentation shared by space.py and matte.py (MediaPipe selfie multiclass, optional)."""
from __future__ import annotations

import os
import sys
import urllib.request
from pathlib import Path

MODEL_URL = ("https://storage.googleapis.com/mediapipe-models/image_segmenter/"
             "selfie_multiclass_256x256/float32/latest/selfie_multiclass_256x256.tflite")
MODEL_DIR = Path(os.environ.get("VIDEO_EDITOR_MODELS", Path.home() / ".cache" / "video-editor" / "models"))
# Categories in selfie_multiclass: 0 background, 1 hair, 2 body skin, 3 face skin, 4 clothes, 5 other.


def model_path(download: bool = True) -> Path | None:
    p = MODEL_DIR / "selfie_multiclass_256x256.tflite"
    if p.exists():
        return p
    if not download:
        return None
    MODEL_DIR.mkdir(parents=True, exist_ok=True)
    print(f"downloading segmentation model (about 16 MB) to {p}", file=sys.stderr)
    try:
        urllib.request.urlretrieve(MODEL_URL, p)
    except Exception as e:  # network blocked, offline...
        print(f"could not download the model ({e}); put it at {p} by hand", file=sys.stderr)
        return None
    return p


class Segmenter:
    """Returns per pixel probabilities: person (1 - background) and head (hair + face skin)."""

    def __init__(self):
        import mediapipe as mp
        from mediapipe.tasks import python as mpt
        from mediapipe.tasks.python import vision
        mp_path = model_path()
        if mp_path is None:
            raise RuntimeError("segmentation model unavailable")
        opts = vision.ImageSegmenterOptions(
            base_options=mpt.BaseOptions(model_asset_path=str(mp_path)),
            running_mode=vision.RunningMode.IMAGE,
            output_confidence_masks=True, output_category_mask=False)
        self._mp = mp
        self._seg = vision.ImageSegmenter.create_from_options(opts)

    def close(self):
        """Close explicitly; letting the interpreter do it at exit prints a harmless traceback."""
        try:
            self._seg.close()
        except Exception:
            pass

    def __call__(self, rgb):
        import numpy as np
        img = self._mp.Image(image_format=self._mp.ImageFormat.SRGB, data=np.ascontiguousarray(rgb))
        masks = [m.numpy_view() for m in self._seg.segment(img).confidence_masks]
        person = 1.0 - masks[0]
        head = masks[1] + masks[3]
        return person.astype("float32"), np.clip(head, 0, 1).astype("float32")


def available() -> bool:
    try:
        import mediapipe  # noqa: F401
        return True
    except Exception:
        return False
