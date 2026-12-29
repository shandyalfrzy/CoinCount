import argparse
import glob
import math
import os
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageOps
from ultralytics import YOLO

NOMINAL_VALUES = {"100": 100, "200": 200, "500": 500, "1000": 1000}
CLASS_ORDER = ["100", "200", "500", "1000", "bukan_koin"]
ANGLES = np.linspace(0, 2 * np.pi, 60, endpoint=False)
COS_A = np.cos(ANGLES)
SIN_A = np.sin(ANGLES)
MASK_BG_GRAY = 190

MODE_PARAMS = {
    "sensitif": {
        "p2_shift": -6,
        "min_cov": 0.44,
        "min_score": 14.0,
        "min_quad": 0.18,
        "max_gap": 16,
        "min_tex_frac": 0.05,
        "min_active_q": 2,
        "yolo_rescue_conf": 0.45,
        "max_p_bukan": 0.55,
        "min_best_coin": 0.28,
        "allow_bukan_top1": True,
    },
    "normal": {
        "p2_shift": 0,
        "min_cov": 0.52,
        "min_score": 18.0,
        "min_quad": 0.25,
        "max_gap": 13,
        "min_tex_frac": 0.08,
        "min_active_q": 3,
        "yolo_rescue_conf": 0.65,
        "max_p_bukan": 0.45,
        "min_best_coin": 0.30,
        "allow_bukan_top1": False,
    },
    "ketat": {
        "p2_shift": 5,
        "min_cov": 0.60,
        "min_score": 24.0,
        "min_quad": 0.35,
        "max_gap": 9,
        "min_tex_frac": 0.12,
        "min_active_q": 3,
        "yolo_rescue_conf": 0.75,
        "max_p_bukan": 0.30,
        "min_best_coin": 0.45,
        "allow_bukan_top1": False,
    },
}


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


def coin_interior_texture(gray, cx, cy, r):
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


def find_candidates(pil_rgb, det_model, mode, use_yolo):
    p = MODE_PARAMS[mode]
    img_w, img_h = pil_rgb.size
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
    raw = []
    p2_shift = p["p2_shift"]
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
                raw.append((float(c[0]), float(c[1]), float(c[2]), "hough", 0.0))

    for ch in (blur_g, blur_b):
        for ttype in (cv2.THRESH_BINARY + cv2.THRESH_OTSU, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU):
            _, mask = cv2.threshold(ch, 0, 255, ttype)
            cnts, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            for cnt in sorted(cnts, key=cv2.contourArea, reverse=True)[:15]:
                area = cv2.contourArea(cnt)
                (cx, cy), r = cv2.minEnclosingCircle(cnt)
                if min_side * 0.04 <= r <= min_side * 0.42:
                    if area / (math.pi * r * r + 1e-6) > 0.65:
                        raw.append((float(cx), float(cy), float(r), "contour", 0.0))

    yolo_raw = []
    if use_yolo and det_model is not None:
        det_res = det_model.predict(pil_rgb, conf=0.20, iou=0.45, verbose=False)[0]
        for box in det_res.boxes:
            x1, y1, x2, y2 = box.xyxy[0].cpu().numpy()
            bw, bh = float(x2 - x1), float(y2 - y1)
            conf = float(box.conf[0])
            cx = ((x1 + x2) / 2.0) * scale
            cy = ((y1 + y2) / 2.0) * scale
            r = ((bw + bh) / 4.0) * scale
            yolo_raw.append((cx, cy, r, conf, bw, bh))
            if min(bw, bh) >= 16 and (0.68 <= bw / max(1.0, bh) <= 1.47):
                raw.append((cx, cy, r, "yolo", conf))

    verified = []
    rejected = []
    for cx, cy, r, source, det_conf in raw:
        score, coverage, min_quad_cov, max_gap, r_ref = radial_edge_score(
            gx_g, gy_g, gx_b, gy_b, cx, cy, r
        )
        edge_ok = (
            coverage >= p["min_cov"]
            and min_quad_cov >= p["min_quad"]
            and max_gap <= p["max_gap"]
            and score >= p["min_score"]
        )
        yolo_ok = (
            source == "yolo"
            and det_conf >= p["yolo_rescue_conf"]
            and coverage >= 0.45
            and min_quad_cov >= 0.25
        )
        tex_frac, active_q = coin_interior_texture(gray, cx, cy, r_ref)
        tex_ok = tex_frac >= p["min_tex_frac"] and active_q >= p["min_active_q"]

        rec = {
            "cx": cx,
            "cy": cy,
            "r": r_ref,
            "cx_orig": cx / scale,
            "cy_orig": cy / scale,
            "r_orig": r_ref / scale,
            "source": source,
            "det_conf": det_conf,
            "score": score,
            "coverage": coverage,
            "min_quad": min_quad_cov,
            "max_gap": max_gap,
            "tex_frac": tex_frac,
            "active_q": active_q,
            "edge_ok": edge_ok,
            "yolo_ok": yolo_ok,
            "tex_ok": tex_ok,
        }
        if (edge_ok or yolo_ok) and tex_ok:
            verified.append(rec)
        else:
            rejected.append(rec)

    verified.sort(key=lambda d: (1 if d["edge_ok"] else 0, d["score"]), reverse=True)
    accepted = []
    for cand in verified:
        c_tuple = (cand["cx"], cand["cy"], cand["r"])
        hit = None
        for a in accepted:
            if circles_overlap_too_much(c_tuple, (a["cx"], a["cy"], a["r"])):
                hit = a
                break
        if hit is not None:
            tag = f"{cand['source']}({cand['det_conf']:.2f})" if cand["source"] == "yolo" else cand["source"]
            hit["alt_sources"].add(tag)
            continue
        cand["alt_sources"] = set()
        accepted.append(cand)

    for a in accepted:
        for r_item in raw:
            if r_item[3] == a["source"] and math.hypot(r_item[0] - a["cx"], r_item[1] - a["cy"]) < 1e-3:
                continue
            if circles_overlap_too_much((r_item[0], r_item[1], r_item[2]), (a["cx"], a["cy"], a["r"])):
                tag = f"{r_item[3]}({r_item[4]:.2f})" if r_item[3] == "yolo" else f"{r_item[3]}(raw)"
                a["raw_overlaps"].add(tag) if "raw_overlaps" in a else a.setdefault("raw_overlaps", {tag})

    for a in accepted:
        a.setdefault("raw_overlaps", set())

    return accepted, rejected, yolo_raw, scale


def extract_square_crop(src_np, cx, cy, half, fill_value=MASK_BG_GRAY):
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


def apply_circular_mask(crop_np, local_cx, local_cy, r, bg_val=MASK_BG_GRAY):
    ch, cw = crop_np.shape[:2]
    yy, xx = np.ogrid[:ch, :cw]
    dist = np.sqrt((xx - local_cx) ** 2 + (yy - local_cy) ** 2)
    alpha = np.clip((r * 1.01 - dist) / 2.5, 0.0, 1.0)[:, :, None]
    bg = np.full_like(crop_np, bg_val, dtype=np.float32)
    return np.clip(crop_np.astype(np.float32) * alpha + bg * (1.0 - alpha), 0, 255).astype(np.uint8)


def normalize_coin_lighting(crop_np, local_cx, local_cy, r, use_gamma=True, use_clahe=True):
    lab = cv2.cvtColor(crop_np, cv2.COLOR_RGB2LAB)
    l_ch, a_ch, b_ch = cv2.split(lab)

    ch, cw = crop_np.shape[:2]
    yy, xx = np.ogrid[:ch, :cw]
    inside = ((xx - local_cx) ** 2 + (yy - local_cy) ** 2) <= (r * 0.88) ** 2
    med_l = float(np.median(l_ch[inside])) if np.any(inside) else float(np.median(l_ch))

    l_work = l_ch
    if use_gamma and 15.0 < med_l < 130.0:
        gamma = math.log(140.0 / 255.0) / math.log(med_l / 255.0)
        gamma = float(np.clip(gamma, 0.55, 0.95))
        lut = np.array([min(255, int(((i / 255.0) ** gamma) * 255.0)) for i in range(256)], dtype=np.uint8)
        l_work = cv2.LUT(l_ch, lut)

    if use_clahe:
        clahe = cv2.createCLAHE(clipLimit=2.5, tileGridSize=(6, 6))
        l_work = clahe.apply(l_work)
    return cv2.cvtColor(cv2.merge((l_work, a_ch, b_ch)), cv2.COLOR_LAB2RGB), med_l


def probs_to_dict(probs, names):
    out = {k: 0.0 for k in CLASS_ORDER}
    for i, n in names.items():
        key = str(n)
        out[key] = float(probs[i])
    return out


def eval_stage2_variants(src_np, cx, cy, r, cls_model):
    extracted = extract_square_crop(src_np, cx, cy, half=r * 1.06)
    if extracted is None:
        return None, None
    raw_sq, x1, y1 = extracted
    local_cx, local_cy = cx - x1, cy - y1

    masked_sq = apply_circular_mask(raw_sq, local_cx, local_cy, r)
    gamma_sq, med_l = normalize_coin_lighting(raw_sq, local_cx, local_cy, r, use_gamma=True, use_clahe=False)
    gamma_masked_sq = apply_circular_mask(gamma_sq, local_cx, local_cy, r)
    enh_sq, _ = normalize_coin_lighting(raw_sq, local_cx, local_cy, r, use_gamma=True, use_clahe=True)
    enh_masked_sq = apply_circular_mask(enh_sq, local_cx, local_cy, r)
    enh_after_mask_sq, _ = normalize_coin_lighting(masked_sq, local_cx, local_cy, r, use_gamma=True, use_clahe=True)
    enh_after_mask_sq = apply_circular_mask(enh_after_mask_sq, local_cx, local_cy, r)

    orig_224 = cv2.resize(raw_sq, (224, 224), interpolation=cv2.INTER_AREA)
    masked_224 = cv2.resize(masked_sq, (224, 224), interpolation=cv2.INTER_AREA)
    gamma_224 = cv2.resize(gamma_masked_sq, (224, 224), interpolation=cv2.INTER_AREA)
    enh_224 = cv2.resize(enh_masked_sq, (224, 224), interpolation=cv2.INTER_AREA)
    enh_am_224 = cv2.resize(enh_after_mask_sq, (224, 224), interpolation=cv2.INTER_AREA)

    batch = [
        Image.fromarray(orig_224),
        Image.fromarray(masked_224),
        Image.fromarray(enh_224),
        Image.fromarray(enh_am_224),
    ]
    for arr in (masked_224, gamma_224, enh_224):
        for k in range(4):
            batch.append(Image.fromarray(np.ascontiguousarray(np.rot90(arr, k))))
    for deg in range(0, 360, 45):
        if deg == 0:
            rot = orig_224
        else:
            mat = cv2.getRotationMatrix2D((112.0, 112.0), deg, 1.0)
            rot = cv2.warpAffine(orig_224, mat, (224, 224), borderMode=cv2.BORDER_REPLICATE)
        batch.append(Image.fromarray(np.ascontiguousarray(rot)))

    results = cls_model.predict(batch, verbose=False)
    names = results[0].names
    p = [res.probs.data.cpu().numpy().astype(np.float32) for res in results]

    p_raw = p[0]
    p_mask = p[1]
    p_clahe_1 = p[2]
    p_mask_then_clahe_1 = p[3]
    p_mask_tta4 = np.mean(p[4:8], axis=0)
    p_gamma_tta4 = np.mean(p[8:12], axis=0)
    p_clahe_tta4 = np.mean(p[12:16], axis=0)
    p_raw_tta8 = np.mean(p[16:24], axis=0)
    p_app_full = (0.5 * p_raw + 1.0 * p_mask + 2.0 * np.sum(p[12:16], axis=0)) / 9.5

    variants = {
        "raw": probs_to_dict(p_raw, names),
        "raw_tta8": probs_to_dict(p_raw_tta8, names),
        "mask": probs_to_dict(p_mask, names),
        "mask_tta4": probs_to_dict(p_mask_tta4, names),
        "gamma_tta4": probs_to_dict(p_gamma_tta4, names),
        "clahe_1": probs_to_dict(p_clahe_1, names),
        "mask->clahe": probs_to_dict(p_mask_then_clahe_1, names),
        "clahe_tta4": probs_to_dict(p_clahe_tta4, names),
        "app_old": probs_to_dict(p_app_full, names),
    }
    meta = {
        "med_l": med_l,
        "orig_224": orig_224,
        "enh_224": enh_224,
    }
    return variants, meta


def verdict(p_dict, mode):
    p = MODE_PARAMS[mode]
    p_bukan = p_dict["bukan_koin"]
    best_coin = max(NOMINAL_VALUES.keys(), key=lambda k: p_dict[k])
    best_coin_p = p_dict[best_coin]
    top1_all = max(CLASS_ORDER, key=lambda k: p_dict[k])
    rejected = (
        p_bukan >= p["max_p_bukan"]
        or best_coin_p < p["min_best_coin"]
        or (not p["allow_bukan_top1"] and top1_all == "bukan_koin")
    )
    return ("DROP" if rejected else f"KEEP:{best_coin}"), top1_all, p_dict[top1_all]


def format_probs(p_dict):
    return " ".join(f"{k}:{p_dict[k]:.2f}" for k in CLASS_ORDER)


def collect_images(paths):
    exts = {".jpg", ".jpeg", ".png", ".webp", ".bmp"}
    out = []
    for item in paths:
        if os.path.isdir(item):
            for entry in sorted(Path(item).iterdir()):
                if entry.suffix.lower() in exts:
                    out.append(str(entry))
        elif any(ch in item for ch in "*?[]"):
            for m in sorted(glob.glob(item)):
                if Path(m).suffix.lower() in exts:
                    out.append(m)
        elif os.path.isfile(item):
            out.append(item)
    return out


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("images", nargs="+")
    parser.add_argument("--cls-model", default="best_cls.pt")
    parser.add_argument("--det-model", default="best_det.pt")
    parser.add_argument("--mode", choices=["normal", "sensitif", "ketat"], default="normal")
    parser.add_argument("--no-yolo", action="store_true")
    parser.add_argument("--show-rejected", action="store_true")
    parser.add_argument("--save-dir", default="")
    args = parser.parse_args()

    img_paths = collect_images(args.images)
    if not img_paths:
        raise SystemExit("Tidak ada file gambar ditemukan.")

    cls_model = YOLO(args.cls_model)
    det_model = None if args.no_yolo or not os.path.exists(args.det_model) else YOLO(args.det_model)

    if args.save_dir:
        os.makedirs(args.save_dir, exist_ok=True)

    for img_path in img_paths:
        pil_rgb = ImageOps.exif_transpose(Image.open(img_path)).convert("RGB")
        src_np = np.array(pil_rgb)
        accepted, rejected, yolo_raw, scale = find_candidates(pil_rgb, det_model, args.mode, not args.no_yolo)

        print(f"\n{'=' * 96}")
        print(f"IMAGE: {img_path} | size={pil_rgb.size[0]}x{pil_rgb.size[1]} | mode={args.mode} | yolo={'OFF' if det_model is None else 'ON'}")
        print(f"Candidates accepted={len(accepted)} | rejected_stage1={len(rejected)} | raw_yolo_boxes(conf>=0.20)={len(yolo_raw)}")

        if yolo_raw:
            print("  YOLO raw boxes:")
            for yi, (cx, cy, r, conf, bw, bh) in enumerate(yolo_raw, 1):
                print(f"    Y{yi}: pos=({cx/scale:.0f},{cy/scale:.0f},r={r/scale:.0f}) conf={conf:.3f} wh={bw:.0f}x{bh:.0f} ar={bw/max(1.0,bh):.2f}")

        vis = src_np.copy()
        for idx, c in enumerate(accepted, 1):
            variants, meta = eval_stage2_variants(src_np, c["cx_orig"], c["cy_orig"], c["r_orig"], cls_model)
            if variants is None:
                continue
            v_app, _, _ = verdict(variants["raw_tta8"], args.mode)
            v_old, _, _ = verdict(variants["app_old"], args.mode)
            v_raw, _, _ = verdict(variants["raw"], args.mode)
            alt_str = ",".join(sorted(c["alt_sources"])) if c["alt_sources"] else "-"
            raw_ov = ",".join(sorted(c["raw_overlaps"])) if c["raw_overlaps"] else "-"

            print(
                f"\n  [#{idx}] pos=({c['cx_orig']:.0f},{c['cy_orig']:.0f},r={c['r_orig']:.0f}) "
                f"src={c['source']} det_conf={c['det_conf']:.2f} medL={meta['med_l']:.0f}"
            )
            print(
                f"       stage1: score={c['score']:.1f} cov={c['coverage']:.2f} minQ={c['min_quad']:.2f} "
                f"gap={c['max_gap']} tex={c['tex_frac']:.2f} actQ={c['active_q']} "
                f"edge_ok={c['edge_ok']} yolo_ok={c['yolo_ok']}"
            )
            print(f"       overlap: verified_alt=[{alt_str}] raw_any=[{raw_ov}]")
            print(f"       verdict: raw_tta8={v_app} | app_old={v_old} | raw={v_raw}")
            for name in ("raw", "raw_tta8", "mask", "mask_tta4", "gamma_tta4", "clahe_1", "mask->clahe", "clahe_tta4", "app_old"):
                vd, top1, top1p = verdict(variants[name], args.mode)
                print(f"       {name:11s}: {format_probs(variants[name])}  => {vd} (top1={top1}:{top1p:.2f})")

            color = (0, 200, 0) if v_app.startswith("KEEP") else (180, 180, 180)
            cv2.circle(vis, (int(round(c["cx_orig"])), int(round(c["cy_orig"]))), int(round(c["r_orig"])), color, 3, cv2.LINE_AA)
            cv2.putText(
                vis,
                f"#{idx} {v_app} ({c['source']})",
                (max(4, int(round(c["cx_orig"] - c["r_orig"]))), max(24, int(round(c["cy_orig"] - c["r_orig"])) - 6)),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                color,
                2,
                cv2.LINE_AA,
            )

            if args.save_dir:
                stem = Path(img_path).stem
                cv2.imwrite(
                    os.path.join(args.save_dir, f"{stem}_c{idx}_orig.jpg"),
                    cv2.cvtColor(meta["orig_224"], cv2.COLOR_RGB2BGR),
                )
                cv2.imwrite(
                    os.path.join(args.save_dir, f"{stem}_c{idx}_enh.jpg"),
                    cv2.cvtColor(meta["enh_224"], cv2.COLOR_RGB2BGR),
                )

        if args.show_rejected and rejected:
            near = [r for r in rejected if r["coverage"] >= 0.40 or r["source"] == "yolo"]
            print(f"\n  Rejected stage-1 (showing {min(15, len(near))}/{len(rejected)} near-miss):")
            for r in sorted(near, key=lambda x: (1 if x["source"] == "yolo" else 0, x["score"]), reverse=True)[:15]:
                print(
                    f"    src={r['source']:7s} pos=({r['cx_orig']:.0f},{r['cy_orig']:.0f},r={r['r_orig']:.0f}) "
                    f"conf={r['det_conf']:.2f} score={r['score']:.1f} cov={r['coverage']:.2f} minQ={r['min_quad']:.2f} "
                    f"gap={r['max_gap']} tex={r['tex_frac']:.2f} actQ={r['active_q']} "
                    f"edge={r['edge_ok']} yolo={r['yolo_ok']} tex_ok={r['tex_ok']}"
                )

        if args.save_dir:
            stem = Path(img_path).stem
            cv2.imwrite(
                os.path.join(args.save_dir, f"{stem}_eval.jpg"),
                cv2.cvtColor(vis, cv2.COLOR_RGB2BGR),
            )


if __name__ == "__main__":
    main()
