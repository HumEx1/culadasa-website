"""Teacher photos: a square crop centred on the face, gentle light correction, an optional shared look, and notes on
photos that may be too small or blurred (docs/TEACHER_PROFILES_PLAN.md, "Photos").

Used by tools/import_teacher_profiles.py; can also be run on its own:
    python3 tools/photo.py <in.jpg> <out.jpg> [--fix-light] [--look none|warm|mono]

For now (D, 28 Nov 2026) photos are published as sent, only cropped and sized: --fix-light and --look are off until
the group has seen real profiles on the page.

Needs Pillow, numpy and OpenCV 4 (pip install pillow numpy "opencv-python-headless<5"). Without OpenCV it still works,
with a centre crop biased upwards instead of finding the face. Face finder: OpenCV's frontal-face model, kept in
tools/data/ (Intel licence, in the file's header).
"""
import pathlib, sys
from PIL import Image, ImageOps, ImageFilter, ImageEnhance
import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
CASCADE = HERE / 'data' / 'haarcascade_frontalface_default.xml'
SIZE = 800            # published square, in pixels
MIN_SIDE = 400        # a crop smaller than this is flagged as low resolution
BLUR_LIMIT = 60       # variance of the Laplacian below this is flagged as possibly blurred
FACE_SCALE = 3.2      # crop side = face width x this (head and shoulders)
FACE_Y = 0.42         # face centre sits this far down the crop


def find_face(im):
    """Largest face as (x, y, w, h), or None."""
    try:
        import cv2
        c = cv2.CascadeClassifier(str(CASCADE))
        if c.empty():
            return None
    except Exception:
        return None
    g = np.asarray(im.convert('L'))
    m = min(g.shape)
    faces = c.detectMultiScale(g, 1.1, 5, minSize=(max(30, m // 12),) * 2)
    return max(faces, key=lambda f: f[2] * f[3]) if len(faces) else None


def crop_box(im, face):
    W, H = im.size
    if face is None:   # no face found: the largest square, a little above centre, where heads usually are
        s = min(W, H)
        x, y = (W - s) // 2, int((H - s) * 0.25)
        return (x, y, x + s, y + s)
    fx, fy, fw, fh = face
    # head and shoulders, but never zoomed in below MIN_SIDE pixels when the photo has more to give
    s = int(min(max(fw * FACE_SCALE, MIN_SIDE), W, H))
    cx, cy = fx + fw / 2, fy + fh / 2
    x = int(min(max(cx - s / 2, 0), W - s))
    y = int(min(max(cy - s * FACE_Y, 0), H - s))
    return (x, y, x + s, y + s)


def sharpness(im):
    g = np.asarray(im.convert('L').resize((400, 400)), dtype=float)
    lap = g[1:-1, 1:-1] * -4 + g[:-2, 1:-1] + g[2:, 1:-1] + g[1:-1, :-2] + g[1:-1, 2:]
    return float(lap.var())


def correct(im):
    """Even out light and colour without changing the character of the photo."""
    im = Image.blend(im, ImageOps.autocontrast(im, cutoff=0.5, preserve_tone=True), 0.5)   # half-strength levels
    a = np.asarray(im, dtype=float)
    means = a.reshape(-1, 3).mean(0)
    # a quarter-strength grey-world white balance, at most 6% per channel, so warm or candle-lit scenes stay warm
    gain = np.clip(1 + 0.25 * (means.mean() / np.maximum(means, 1) - 1), 0.94, 1.06)
    im = Image.fromarray(np.clip(a * gain, 0, 255).astype('uint8'))
    return im.filter(ImageFilter.UnsharpMask(radius=1.5, percent=40, threshold=3))


def look(im, name):
    """A shared look, so photos taken in different light sit together on one page."""
    if name == 'warm':
        im = ImageEnhance.Color(im).enhance(0.9)
        a = np.asarray(im, dtype=float)
        a = a * [1.03, 1.0, 0.95]                 # slightly warmer
        a = 14 + a * (255 - 14) / 255             # lifted blacks, a softer printed feel
        return Image.fromarray(np.clip(a, 0, 255).astype('uint8'))
    if name == 'mono':   # duotone from the site's dark ink to its paper colour
        g = np.asarray(ImageOps.autocontrast(im.convert('L'), cutoff=1), dtype=float)[..., None] / 255
        dark, light = np.array([0x1e, 0x2a, 0x33]), np.array([0xf5, 0xef, 0xe2])
        return Image.fromarray((dark + (light - dark) * g).astype('uint8'))
    return im


def process(src, dest, look_name='none', fix_light=False):
    """Save a published square photo; return notes for the reviewer (empty when all is well)."""
    im = ImageOps.exif_transpose(Image.open(src)).convert('RGB')
    face = find_face(im)
    box = crop_box(im, face)
    side = box[2] - box[0]
    out = im.crop(box)
    notes = []
    if face is None:
        notes.append('no face found, centre crop used; check the framing')
    if side < MIN_SIDE:
        notes.append(f'low resolution ({side} px square; {MIN_SIDE}+ is better)')
    if sharpness(out) < BLUR_LIMIT:
        notes.append('may be blurred')
    if fix_light:
        out = correct(out)
    out = look(out, look_name).resize((SIZE, SIZE), Image.LANCZOS)
    out.save(dest, 'JPEG', quality=85, optimize=True)
    return notes


if __name__ == '__main__':
    args = sys.argv[1:]
    lk = 'none'
    fx = '--fix-light' in args
    args = [x for x in args if x != '--fix-light']
    if '--look' in args:
        i = args.index('--look'); lk = args[i + 1]; del args[i:i + 2]
    if len(args) != 2:
        sys.exit(__doc__)
    for n in process(args[0], args[1], lk, fx):
        print('note:', n)
