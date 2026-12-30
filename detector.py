import math
import os

import cv2
import numpy as np
from PIL import Image
from ultralytics import YOLO

from baca_nominal import baca_nominal

DET_MODEL_PATH = "best_det.pt"
CLS_MODEL_PATH = "best_cls.pt"

NOMINAL_VALUES = {
    "100": 100,
    "200": 200,
    "500": 500,
    "1000": 1000,
}

NOMINAL_COLORS = {
    "100": (41, 128, 185),
    "200": (39, 174, 96),
    "500": (241, 196, 15),
    "1000": (192, 57, 43),
}

TEXT_COLORS = {
    "100": (255, 255, 255),
    "200": (255, 255, 255),
    "500": (0, 0, 0),
    "1000": (255, 255, 255),
}

ANGLES = np.linspace(0, 2 * np.pi, 60, endpoint=False)
COS_A = np.cos(ANGLES)
SIN_A = np.sin(ANGLES)
MASK_BG_GRAY = 190


def format_rupiah(amount: int) -> str:
    return f"Rp{amount:,}".replace(",", ".")


def load_models(cls_path: str = CLS_MODEL_PATH, det_path: str = DET_MODEL_PATH):
    cls_model = YOLO(cls_path)
    det_model = YOLO(det_path) if os.path.exists(det_path) else None
    return cls_model, det_model


def radial_edge_score(gx_g, gy_g, gx_b, gy_b, cx, cy, r, edge_thresh=20.0):
    h, w = gx_g.shape
    best_rad = np.zeros(len(ANGLES), dtype=np.float32)
    best_dr = np.zeros(len(ANGLES), dtype=np.float32)
    valid_any = np.zeros(len(ANGLES), dtype=bool)

    for dr in (-2, -1, 0, 1, 2):
        rr = r + dr
        if rr <= 6:
            continue
        xs = np.round(cx + rr * COS_A).astype(np.int32)
        ys = np.round(cy + rr * SIN_A).astype(np.int32)
        valid = (xs >= 0) & (xs < w) & (ys >= 0) & (ys < h)
        if float(np.mean(valid)) < 0.72:
            continue

        valid_any |= valid
        xv, yv = xs[valid], ys[valid]
        ca, sa = COS_A[valid], SIN_A[valid]

        gxg_v, gyg_v = gx_g[yv, xv], gy_g[yv, xv]
        pg = np.abs(gxg_v * ca + gyg_v * sa)
        mag_g = np.sqrt(gxg_v * gxg_v + gyg_v * gyg_v)
        pg_eff = np.where((pg / (mag_g + 1e-6)) >= 0.60, pg, pg * 0.25)

        gxb_v, gyb_v = gx_b[yv, xv], gy_b[yv, xv]
        pb = np.abs(gxb_v * ca + gyb_v * sa)
        mag_b = np.sqrt(gxb_v * gxb_v + gyb_v * gyb_v)
        pb_eff = np.where((pb / (mag_b + 1e-6)) >= 0.60, pb * 1.4, pb * 0.35)

        proj = np.maximum(pg_eff, pb_eff)
        curr = best_rad[valid]
        better = proj > curr
        curr[better] = proj[better]
        best_rad[valid] = curr

        dr_curr = best_dr[valid]
        dr_curr[better] = float(dr)
        best_dr[valid] = dr_curr

    if float(np.mean(valid_any)) < 0.72:
        return 0.0, 0.0, 0.0, len(ANGLES), float(r)

    vals = best_rad[valid_any]
    coverage = float(np.mean(vals > edge_thresh))
    mean_edge = float(np.median(vals)) * 0.5 + float(np.mean(vals)) * 0.5
    score = mean_edge * (coverage ** 1.5)
    r_refined = max(12.0, float(r) + float(np.median(best_dr[valid_any])))

    quad_covs = []
    for start in (0, 15, 30, 45):
        qv = valid_any[start:start + 15]
        if int(np.sum(qv)) >= 6:
            quad_covs.append(float(np.mean(best_rad[start:start + 15][qv] > edge_thresh)))
    min_quad_cov = min(quad_covs) if len(quad_covs) >= 3 else 0.0

    has_edge_or_oof = (best_rad > edge_thresh) | (~valid_any)
    if np.all(has_edge_or_oof):
        max_gap = 0
    elif not np.any(has_edge_or_oof):
        max_gap = len(ANGLES)
    else:
        max_gap = 0
        cur = 0
        for flag in np.concatenate([has_edge_or_oof, has_edge_or_oof]):
            if flag:
                cur = 0
            else:
                cur += 1
                if cur > max_gap:
                    max_gap = cur
        max_gap = min(max_gap, len(ANGLES))

    return score, coverage, min_quad_cov, max_gap, r_refined


def coin_interior_texture(gray: np.ndarray, cx: float, cy: float, r: float):
    h, w = gray.shape
    r_in = r * 0.68
    if r_in < 8.0:
        return 0.0, 0

    x1 = max(0, int(math.floor(cx - r_in)))
    y1 = max(0, int(math.floor(cy - r_in)))
    x2 = min(w, int(math.ceil(cx + r_in)))
    y2 = min(h, int(math.ceil(cy + r_in)))
    if (x2 - x1) < 8 or (y2 - y1) < 8:
        return 0.0, 0

    patch = gray[y1:y2, x1:x2]
    scale_p = 80.0 / max(1.0, 2.0 * r_in)
    nw = max(8, int(round(patch.shape[1] * scale_p)))
    nh = max(8, int(round(patch.shape[0] * scale_p)))
    interp = cv2.INTER_AREA if scale_p < 1.0 else cv2.INTER_LINEAR
    patch_r = cv2.resize(patch, (nw, nh), interpolation=interp)

    cx_p = (cx - x1) * scale_p
    cy_p = (cy - y1) * scale_p
    r_p = r_in * scale_p
    yy, xx = np.ogrid[:nh, :nw]
    inside = ((xx - cx_p) ** 2 + (yy - cy_p) ** 2) <= (r_p ** 2)
    if int(np.sum(inside)) < 30:
        return 0.0, 0

    blur_p = cv2.GaussianBlur(patch_r, (3, 3), 0.7)
    gx = cv2.Sobel(blur_p, cv2.CV_32F, 1, 0, ksize=3)
    gy = cv2.Sobel(blur_p, cv2.CV_32F, 0, 1, ksize=3)
    mag = cv2.magnitude(gx, gy)

    med_lum = float(np.median(blur_p[inside]))
    lum_scale = float(np.clip(med_lum / 128.0, 0.45, 1.45))
    norm_mag = mag / lum_scale
    tex_frac = float(np.mean(norm_mag[inside] > 26.0))

    q_masks = (
        (yy < cy_p) & (xx < cx_p),
        (yy < cy_p) & (xx >= cx_p),
        (yy >= cy_p) & (xx < cx_p),
        (yy >= cy_p) & (xx >= cx_p),
    )
    active_q = 0
    for qm in q_masks:
        sub = inside & qm
        if int(np.sum(sub)) >= 10 and float(np.mean(norm_mag[sub] > 22.0)) >= 0.03:
            active_q += 1

    return tex_frac, active_q


def circles_overlap_too_much(c1, c2):
    x1, y1, r1 = c1
    x2, y2, r2 = c2
    d = math.hypot(x1 - x2, y1 - y2)
    if d < 0.84 * (r1 + r2):
        return True
    if d + min(r1, r2) <= max(r1, r2) * 1.15:
        return True
    return False


def find_coin_circles(pil_rgb: Image.Image, det_model, mode: str, use_yolo_assist: bool):
    img_w, img_h = pil_rgb.size
    if img_w == 0 or img_h == 0:
        return []

    if mode == "sensitif":
        p2_shift, min_cov, min_score = -6, 0.44, 14.0
        min_quad, max_gap_allowed = 0.18, 16
        min_tex_frac, min_active_q = 0.05, 2
        yolo_rescue_conf = 0.45
    elif mode == "ketat":
        p2_shift, min_cov, min_score = 5, 0.60, 24.0
        min_quad, max_gap_allowed = 0.35, 9
        min_tex_frac, min_active_q = 0.12, 3
        yolo_rescue_conf = 0.75
    else:
        p2_shift, min_cov, min_score = 0, 0.52, 18.0
        min_quad, max_gap_allowed = 0.25, 13
        min_tex_frac, min_active_q = 0.08, 3
        yolo_rescue_conf = 0.65

    if use_yolo_assist and det_model is not None:
        yolo_conf = 0.35 if mode == "sensitif" else (0.60 if mode == "ketat" else 0.45)
        det_res = det_model.predict(pil_rgb, conf=yolo_conf, iou=0.45, verbose=False)[0]
        accepted_yolo = []
        for box in det_res.boxes:
            x1, y1, x2, y2 = box.xyxy[0].cpu().numpy()
            bw, bh = float(x2 - x1), float(y2 - y1)
            if min(bw, bh) < 16 or not (0.68 <= bw / max(1.0, bh) <= 1.47):
                continue
            cx = float(x1 + x2) / 2.0
            cy = float(y1 + y2) / 2.0
            r = float(bw + bh) / 4.0
            det_conf = float(box.conf[0])
            accepted_yolo.append(
                {
                    "cx": cx,
                    "cy": cy,
                    "r": r,
                    "source": "yolo",
                    "score": det_conf * 100.0,
                    "coverage": 1.0,
                    "det_conf": det_conf,
                }
            )
        return accepted_yolo

    scale = min(1.0, 640.0 / float(max(img_w, img_h)))
    work_w = max(32, int(round(img_w * scale)))
    work_h = max(32, int(round(img_h * scale)))
    work_rgb = np.array(pil_rgb.resize((work_w, work_h), Image.BILINEAR))

    gray = cv2.cvtColor(work_rgb, cv2.COLOR_RGB2GRAY)
    lab_b = cv2.cvtColor(work_rgb, cv2.COLOR_RGB2LAB)[:, :, 2]

    blur_g = cv2.GaussianBlur(gray, (5, 5), 1.2)
    blur_b = cv2.GaussianBlur(lab_b, (5, 5), 1.2)
    clahe_g = cv2.GaussianBlur(
        cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8)).apply(gray),
        (5, 5),
        1.2,
    )

    gx_g = cv2.Sobel(blur_g, cv2.CV_32F, 1, 0, ksize=3)
    gy_g = cv2.Sobel(blur_g, cv2.CV_32F, 0, 1, ksize=3)
    gx_b = cv2.Sobel(blur_b, cv2.CV_32F, 1, 0, ksize=3)
    gy_b = cv2.Sobel(blur_b, cv2.CV_32F, 0, 1, ksize=3)

    min_side = min(work_w, work_h)
    raw_candidates = []

    bands = [
        (blur_g, max(14, int(min_side * 0.04)), int(min_side * 0.11), 28 + p2_shift),
        (blur_g, max(18, int(min_side * 0.095)), int(min_side * 0.22), 31 + p2_shift),
        (blur_g, max(24, int(min_side * 0.19)), int(min_side * 0.42), 35 + p2_shift),
        (clahe_g, max(18, int(min_side * 0.095)), int(min_side * 0.22), 33 + p2_shift),
        (clahe_g, max(24, int(min_side * 0.19)), int(min_side * 0.42), 36 + p2_shift),
        (blur_b, max(18, int(min_side * 0.095)), int(min_side * 0.28), 32 + p2_shift),
    ]

    for src, r_min, r_max, p2 in bands:
        if r_max <= r_min + 2:
            continue
        circles = cv2.HoughCircles(
            src,
            cv2.HOUGH_GRADIENT,
            dp=1.4,
            minDist=max(18, int(r_min * 1.45)),
            param1=100,
            param2=max(16, p2),
            minRadius=r_min,
            maxRadius=r_max,
        )
        if circles is not None:
            for c in circles[0][:30]:
                raw_candidates.append((float(c[0]), float(c[1]), float(c[2]), "hough", 0.0))

    for ch in (blur_g, blur_b):
        for ttype in (cv2.THRESH_BINARY + cv2.THRESH_OTSU, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU):
            _, mask = cv2.threshold(ch, 0, 255, ttype)
            cnts, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            for cnt in sorted(cnts, key=cv2.contourArea, reverse=True)[:15]:
                area = cv2.contourArea(cnt)
                (cx, cy), r = cv2.minEnclosingCircle(cnt)
                if min_side * 0.04 <= r <= min_side * 0.42:
                    if area / (math.pi * r * r + 1e-6) > 0.65:
                        raw_candidates.append((float(cx), float(cy), float(r), "contour", 0.0))

    verified = []
    for cx, cy, r, source, det_conf in raw_candidates:
        score, coverage, min_quad_cov, max_gap, r_ref = radial_edge_score(
            gx_g, gy_g, gx_b, gy_b, cx, cy, r
        )
        edge_geo_ok = (
            (coverage >= min_cov)
            and (min_quad_cov >= min_quad)
            and (max_gap <= max_gap_allowed)
            and (score >= min_score)
        )
        yolo_geo_ok = (
            (source == "yolo")
            and (det_conf >= yolo_rescue_conf)
            and (coverage >= 0.45)
            and (min_quad_cov >= 0.25)
        )
        if not (edge_geo_ok or yolo_geo_ok):
            continue

        tex_frac, active_q = coin_interior_texture(gray, cx, cy, r_ref)
        if tex_frac < min_tex_frac or active_q < min_active_q:
            continue

        verified.append(
            {
                "cx": cx,
                "cy": cy,
                "r": r_ref,
                "score": score,
                "coverage": coverage,
                "source": source,
                "edge_ok": edge_geo_ok,
                "det_conf": det_conf,
            }
        )

    verified.sort(key=lambda d: (1 if d["edge_ok"] else 0, d["score"]), reverse=True)

    accepted = []
    for cand in verified:
        c_tuple = (cand["cx"], cand["cy"], cand["r"])
        if any(circles_overlap_too_much(c_tuple, (a["cx"], a["cy"], a["r"])) for a in accepted):
            continue
        accepted.append(cand)

    return [
        {
            "cx": a["cx"] / scale,
            "cy": a["cy"] / scale,
            "r": a["r"] / scale,
            "source": a["source"],
            "score": a["score"],
            "coverage": a["coverage"],
            "det_conf": a["det_conf"],
        }
        for a in accepted
    ]


def extract_square_crop(src_np: np.ndarray, cx: float, cy: float, half: float, fill_value: int = MASK_BG_GRAY):
    h, w = src_np.shape[:2]
    side = int(round(2 * half))
    if side < 16:
        return None
    x1 = int(round(cx - half))
    y1 = int(round(cy - half))
    x2 = x1 + side
    y2 = y1 + side

    out = np.full((side, side, 3), fill_value, dtype=np.uint8)
    sx1, sy1 = max(0, x1), max(0, y1)
    sx2, sy2 = min(w, x2), min(h, y2)
    if sx2 <= sx1 or sy2 <= sy1:
        return None

    dx1, dy1 = sx1 - x1, sy1 - y1
    out[dy1:dy1 + (sy2 - sy1), dx1:dx1 + (sx2 - sx1)] = src_np[sy1:sy2, sx1:sx2]
    return out, x1, y1


def apply_circular_mask(crop_np: np.ndarray, local_cx: float, local_cy: float, r: float, bg_val: int = MASK_BG_GRAY):
    ch, cw = crop_np.shape[:2]
    yy, xx = np.ogrid[:ch, :cw]
    dist = np.sqrt((xx - local_cx) ** 2 + (yy - local_cy) ** 2)
    alpha = np.clip((r * 1.01 - dist) / 2.5, 0.0, 1.0)[:, :, None]
    bg = np.full_like(crop_np, bg_val, dtype=np.float32)
    return np.clip(crop_np.astype(np.float32) * alpha + bg * (1.0 - alpha), 0, 255).astype(np.uint8)


def normalize_coin_lighting(crop_np: np.ndarray, local_cx: float, local_cy: float, r: float):
    lab = cv2.cvtColor(crop_np, cv2.COLOR_RGB2LAB)
    l_ch, a_ch, b_ch = cv2.split(lab)

    ch, cw = crop_np.shape[:2]
    yy, xx = np.ogrid[:ch, :cw]
    inside = ((xx - local_cx) ** 2 + (yy - local_cy) ** 2) <= (r * 0.88) ** 2
    med_l = float(np.median(l_ch[inside])) if np.any(inside) else float(np.median(l_ch))

    l_work = l_ch
    if 15.0 < med_l < 130.0:
        gamma = math.log(140.0 / 255.0) / math.log(med_l / 255.0)
        gamma = float(np.clip(gamma, 0.55, 0.95))
        lut = np.array(
            [min(255, int(((i / 255.0) ** gamma) * 255.0)) for i in range(256)],
            dtype=np.uint8,
        )
        l_work = cv2.LUT(l_ch, lut)

    clahe = cv2.createCLAHE(clipLimit=2.5, tileGridSize=(6, 6))
    l_eq = clahe.apply(l_work)
    return cv2.cvtColor(cv2.merge((l_eq, a_ch, b_ch)), cv2.COLOR_LAB2RGB)


def predict_coin_stage2(src_np: np.ndarray, cx: float, cy: float, r: float, cls_model: YOLO, use_enhance: bool = True):
    extracted = extract_square_crop(src_np, cx, cy, half=r * 1.06)
    if extracted is None:
        return None
    raw_sq, x1, y1 = extracted
    orig_224 = cv2.resize(raw_sq, (224, 224), interpolation=cv2.INTER_AREA)

    if not use_enhance:
        views = []
        for deg in range(0, 360, 45):
            if deg == 0:
                rot = orig_224
            else:
                mat = cv2.getRotationMatrix2D((112.0, 112.0), deg, 1.0)
                rot = cv2.warpAffine(orig_224, mat, (224, 224), borderMode=cv2.BORDER_REPLICATE)
            views.append(Image.fromarray(np.ascontiguousarray(rot)))
        results = cls_model.predict(views, verbose=False)
        names = results[0].names
        probs = np.mean([res.probs.data.cpu().numpy().astype(np.float32) for res in results], axis=0)
        preview_pil = Image.fromarray(orig_224)
    else:
        local_cx, local_cy = cx - x1, cy - y1
        masked_sq = apply_circular_mask(raw_sq, local_cx, local_cy, r)
        enhanced_sq = apply_circular_mask(
            normalize_coin_lighting(raw_sq, local_cx, local_cy, r),
            local_cx,
            local_cy,
            r,
        )
        masked_224 = cv2.resize(masked_sq, (224, 224), interpolation=cv2.INTER_AREA)
        enhanced_224 = cv2.resize(enhanced_sq, (224, 224), interpolation=cv2.INTER_AREA)

        views = [Image.fromarray(orig_224), Image.fromarray(masked_224)]
        weights = [0.5, 1.0]
        for k in range(4):
            views.append(Image.fromarray(np.ascontiguousarray(np.rot90(enhanced_224, k))))
            weights.append(2.0)

        results = cls_model.predict(views, verbose=False)
        names = results[0].names
        probs = np.zeros_like(results[0].probs.data.cpu().numpy(), dtype=np.float32)
        for w, res in zip(weights, results):
            probs += w * res.probs.data.cpu().numpy().astype(np.float32)
        probs /= float(sum(weights))
        preview_pil = Image.fromarray(enhanced_224)

    coin_indices = [i for i, n in names.items() if str(n) in NOMINAL_VALUES]
    bukan_indices = [i for i, n in names.items() if str(n) == "bukan_koin"]
    if not coin_indices:
        return None

    p_bukan = float(sum(probs[i] for i in bukan_indices))
    p_coin = float(sum(probs[i] for i in coin_indices))

    best_coin_idx = max(coin_indices, key=lambda i: probs[i])
    best_coin_name = str(names[best_coin_idx])
    best_coin_conf = float(probs[best_coin_idx])

    order = np.argsort(probs)[::-1]
    top1_all_name = str(names[int(order[0])])
    top2_idx = int(order[1])

    return (
        best_coin_name,
        best_coin_conf,
        str(names[top2_idx]),
        float(probs[top2_idx]),
        top1_all_name,
        p_bukan,
        p_coin,
        preview_pil,
    )


def annotate_coins(pil_rgb: Image.Image, detections: list) -> Image.Image:
    src_np = np.array(pil_rgb)
    annotated = src_np.copy()
    img_h, img_w = annotated.shape[:2]
    thickness = max(3, int(min(img_w, img_h) / 220))
    font_scale = max(0.55, min(img_w, img_h) / 900)
    f_thick = max(1, thickness - 1)

    for d in detections:
        cls_name = d["nominal"]
        if cls_name not in NOMINAL_COLORS:
            continue
        cx, cy, r = d["cx"], d["cy"], d["r"]
        color = NOMINAL_COLORS[cls_name]
        t_color = TEXT_COLORS[cls_name]
        needs_check = d.get("sumber") == "cls" and not d.get("corrected", False)

        cv2.circle(
            annotated,
            (int(round(cx)), int(round(cy))),
            int(round(r)),
            color,
            thickness,
            cv2.LINE_AA,
        )
        if needs_check:
            cv2.circle(
                annotated,
                (int(round(cx)), int(round(cy))),
                int(round(r)) + thickness,
                (217, 119, 6),
                max(2, thickness - 1),
                cv2.LINE_AA,
            )

        label = format_rupiah(NOMINAL_VALUES[cls_name])
        if needs_check:
            label = f"{label} (?)"
        (tw, th), baseline = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, font_scale, f_thick)
        tx = max(4, min(int(round(cx - tw / 2)), img_w - tw - 10))
        ty = max(int(round(cy - r)) - 6, th + 8)

        cv2.rectangle(
            annotated,
            (tx - 4, ty - th - baseline - 2),
            (tx + tw + 6, ty + 4),
            color,
            -1,
        )
        cv2.putText(
            annotated,
            label,
            (tx + 1, ty),
            cv2.FONT_HERSHEY_SIMPLEX,
            font_scale,
            t_color,
            f_thick,
            cv2.LINE_AA,
        )

    return Image.fromarray(annotated)


def count_coins(
    pil_rgb: Image.Image,
    cls_model: YOLO,
    det_model,
    mode: str = "normal",
    use_yolo_assist: bool = True,
    use_enhance: bool = True,
):
    if mode == "sensitif":
        max_p_bukan, min_best_coin, allow_bukan_top1 = 0.55, 0.28, True
    elif mode == "ketat":
        max_p_bukan, min_best_coin, allow_bukan_top1 = 0.30, 0.45, False
    else:
        max_p_bukan, min_best_coin, allow_bukan_top1 = 0.45, 0.30, False

    circles = find_coin_circles(pil_rgb, det_model, mode=mode, use_yolo_assist=use_yolo_assist)
    src_np = np.array(pil_rgb)
    detections = []
    filtered_items = []

    for c in circles:
        cx, cy, r = c["cx"], c["cy"], c["r"]

        if c["source"] == "yolo":
            extracted = extract_square_crop(src_np, cx, cy, half=r * 1.06)
            if extracted is None:
                continue
            raw_sq, _, _ = extracted
            crop_pil = Image.fromarray(raw_sq).convert("RGB")
            preview_pil = crop_pil.resize((224, 224), Image.BICUBIC)
            nominal, sumber = baca_nominal(crop_pil, cls_model)

            if nominal is None or str(nominal) not in NOMINAL_VALUES:
                filtered_items.append(
                    {
                        "cls_name": "bukan_koin",
                        "cls_conf": None,
                        "cls2": f"sumber:{sumber} | det:{c['det_conf']:.2f}",
                        "source": f"yolo/{sumber}",
                        "sumber": sumber,
                        "crop": preview_pil,
                    }
                )
                continue

            cls_name = str(nominal)
            detections.append(
                {
                    "nominal": cls_name,
                    "value": NOMINAL_VALUES[cls_name],
                    "cls_conf": None,
                    "det_conf": c["det_conf"],
                    "sumber": sumber,
                    "cls2": f"sumber:{sumber} | det:{c['det_conf']:.2f}",
                    "source": c["source"],
                    "cx": cx,
                    "cy": cy,
                    "r": r,
                    "crop": preview_pil,
                }
            )
            continue

        pred = predict_coin_stage2(src_np, cx, cy, r, cls_model, use_enhance=use_enhance)
        if pred is None:
            continue

        (
            cls_name,
            cls_conf,
            cls2_name,
            top2_conf,
            top1_all_name,
            p_bukan,
            p_coin,
            preview_pil,
        ) = pred

        is_rejected = (
            p_bukan >= max_p_bukan
            or cls_conf < min_best_coin
            or (not allow_bukan_top1 and top1_all_name == "bukan_koin")
        )

        if is_rejected:
            filtered_items.append(
                {
                    "cls_name": top1_all_name,
                    "cls_conf": p_bukan if top1_all_name == "bukan_koin" else cls_conf,
                    "cls2": f"{cls2_name}:{top2_conf:.2f} | koin:{p_coin:.2f}",
                    "source": c["source"],
                    "sumber": "cls",
                    "crop": preview_pil,
                }
            )
            continue

        detections.append(
            {
                "nominal": cls_name,
                "value": NOMINAL_VALUES[cls_name],
                "cls_conf": cls_conf,
                "det_conf": c.get("det_conf", 0.0),
                "sumber": "cls",
                "cls2": f"{cls2_name}:{top2_conf:.2f} | koin:{p_coin:.2f}",
                "source": c["source"],
                "cx": cx,
                "cy": cy,
                "r": r,
                "crop": preview_pil,
            }
        )

    return annotate_coins(pil_rgb, detections), detections, filtered_items
