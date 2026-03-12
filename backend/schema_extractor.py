import cv2
import numpy as np
import pytesseract
from PIL import Image
import re

def _read_image_bytes(content: bytes):
    nparr = np.frombuffer(content, np.uint8)
    img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
    if img is None:
        raise ValueError("Invalid image")
    return img

def _preprocess(img):
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    blur = cv2.GaussianBlur(gray, (5, 5), 0)
    thr = cv2.adaptiveThreshold(blur, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
                                cv2.THRESH_BINARY, 31, 2)
    inv = 255 - thr
    return inv

def _find_rectangles(bin_img):
    contours, _ = cv2.findContours(bin_img, cv2.RETR_TREE, cv2.CHAIN_APPROX_SIMPLE)
    rects = []
    for c in contours:
        area = cv2.contourArea(c)
        if area < 600:
            continue
        peri = cv2.arcLength(c, True)
        approx = cv2.approxPolyDP(c, 0.015 * peri, True)
        if len(approx) == 4:
            x, y, w, h = cv2.boundingRect(approx)
            if w > 50 and h > 40:
                rects.append((x, y, w, h))
    rects.sort(key=lambda r: (r[1], r[0]))
    return rects

def _ocr_region(img, rect):
    x, y, w, h = rect
    roi = img[y:y+h, x:x+w]
    gray = cv2.cvtColor(roi, cv2.COLOR_BGR2GRAY)
    gray = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY+cv2.THRESH_OTSU)[1]
    pil = Image.fromarray(gray)
    return pytesseract.image_to_string(pil, config="--psm 6")

def _parse_box(text):
    raw = [l.strip() for l in text.splitlines() if l.strip()]
    if not raw:
        return None

    name = re.sub(r'[^A-Za-z0-9_ ]', '', raw[0]).strip().replace(" ", "_")
    if not name:
        return None

    attrs = []
    for line in raw[1:]:
        parts = re.split(r"[ ,;:]+", line)
        for p in parts:
            p = re.sub(r'[^A-Za-z0-9_]', '', p).strip()
            if len(p) > 1:
                attrs.append(p)

    attrs = list(dict.fromkeys(attrs))
    return {"name": name, "attributes": attrs}

def extract_er_json(content: bytes):
    img = _read_image_bytes(content)
    processed = _preprocess(img)
    rects = _find_rectangles(processed)

    entities = []
    for r in rects:
        text = _ocr_region(img, r)
        parsed = _parse_box(text)
        if parsed:
            entities.append(parsed)

    # Detect PK for normal entities
    for e in entities:
        pk = None
        for a in e["attributes"]:
            if a.lower().endswith("id"):
                pk = a
                break
        e["primary_key"] = pk

    # Separate real entities vs relationship nodes (diamonds)
    real_entities = [e for e in entities if len(e["attributes"]) > 0]
    relationships = [e for e in entities if len(e["attributes"]) == 0]

    return {"entities": real_entities, "relationships": relationships}
