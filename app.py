import csv
import os
from collections import Counter
from io import BytesIO, StringIO

import streamlit as st
from PIL import Image, ImageOps

from detector import (
    CLS_MODEL_PATH,
    DET_MODEL_PATH,
    NOMINAL_VALUES,
    annotate_coins,
    count_coins,
    format_rupiah,
    load_models,
)
from ui_components import (
    SCROLLSPY_HTML,
    image_to_data_uri,
    load_styles,
    render_alert,
    render_capabilities_and_coins,
    render_editorial_features,
    render_faq,
    render_footer,
    render_howto_card,
    render_navbar,
    render_results_panel,
    render_tool_header,
    render_upload_highlights,
)

st.set_page_config(
    page_title="CoinCount — Penghitung Koin Rupiah",
    page_icon=os.path.join(os.path.dirname(__file__), "assets", "CoinCount Logo.png"),
    layout="wide",
    initial_sidebar_state="collapsed",
)


@st.cache_resource
def load_cached_models(cls_path: str, det_path: str):
    return load_models(cls_path, det_path)


@st.cache_data
def load_assets() -> dict:
    return {
        "wordmark": image_to_data_uri("CoinCount Wordmark.png", trim=True),
        "coin_100": image_to_data_uri("coin_100.jpg"),
        "coin_200": image_to_data_uri("coin_200.jpg"),
        "coin_500": image_to_data_uri("coin_500.jpg"),
        "coin_1000": image_to_data_uri("coin_1000.jpg"),
    }


def reset_uploader():
    st.session_state["upload_nonce"] = st.session_state.get("upload_nonce", 0) + 1
    st.session_state["last_result"] = None
    st.session_state["overrides"] = {}


def format_override_option(val: str) -> str:
    if val == "bukan_koin":
        return "Bukan koin (hapus)"
    return format_rupiah(NOMINAL_VALUES[val])


def image_to_png_bytes(img: Image.Image) -> bytes:
    buf = BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


def build_csv_bytes(counts: Counter, total_coins: int, total_value: int) -> bytes:
    sio = StringIO()
    writer = csv.writer(sio)
    writer.writerow(["Nominal", "Jumlah Keping", "Subtotal (Rp)"])
    for nom in ("1000", "500", "200", "100"):
        qty = counts.get(nom, 0)
        if qty > 0:
            writer.writerow([format_rupiah(NOMINAL_VALUES[nom]), qty, qty * NOMINAL_VALUES[nom]])
    writer.writerow(["TOTAL", total_coins, total_value])
    return sio.getvalue().encode("utf-8-sig")


if "upload_nonce" not in st.session_state:
    st.session_state["upload_nonce"] = 0
if "last_result" not in st.session_state:
    st.session_state["last_result"] = None
if "overrides" not in st.session_state:
    st.session_state["overrides"] = {}

assets = load_assets()
models_ready = os.path.exists(CLS_MODEL_PATH)

st.markdown(load_styles(), unsafe_allow_html=True)
st.markdown(render_navbar(models_ready, assets["wordmark"]), unsafe_allow_html=True)
st.markdown(render_tool_header(), unsafe_allow_html=True)

if not models_ready:
    st.markdown(
        render_alert(
            "danger",
            "File model tidak ditemukan",
            f"Pastikan <code>{CLS_MODEL_PATH}</code> berada di folder yang sama dengan <code>app.py</code>.",
        ),
        unsafe_allow_html=True,
    )

input_mode = st.segmented_control(
    "Sumber Foto",
    options=["Unggah Foto", "Kamera"],
    default="Unggah Foto",
    label_visibility="collapsed",
    key="input_mode_seg",
)
if input_mode is None:
    input_mode = "Unggah Foto"

nonce = st.session_state["upload_nonce"]
if input_mode == "Unggah Foto":
    input_image = st.file_uploader(
        "Seret & lepas foto koin Rupiah di sini",
        type=["jpg", "jpeg", "png", "webp"],
        key=f"uploader_{nonce}",
        label_visibility="collapsed",
    )
else:
    input_image = st.camera_input(
        "Arahkan kamera lurus ke koin lalu jepret",
        key=f"camera_{nonce}",
    )

mode_label = st.session_state.get("mode_deteksi", "Normal")
mode_map = {
    "Normal": "normal",
    "Lebih sensitif": "sensitif",
    "Lebih ketat": "ketat",
}
use_yolo_assist = st.session_state.get("use_yolo_assist", True)
use_enhance = st.session_state.get("use_enhance", True)
show_debug = st.session_state.get("show_debug", False)

if mode_label == "Lebih sensitif":
    st.markdown(
        render_alert(
            "warning",
            "Mode Lebih Sensitif aktif",
            "Dapat menangkap koin redup/sulit, tetapi berpotensi menambah objek palsu non-koin.",
        ),
        unsafe_allow_html=True,
    )
elif mode_label == "Lebih ketat":
    st.markdown(
        render_alert(
            "info",
            "Mode Lebih Ketat aktif",
            "Meminimalkan deteksi palsu, namun koin yang buram atau silau mungkin terlewat.",
        ),
        unsafe_allow_html=True,
    )

if input_image is not None:
    file_bytes = input_image.getvalue()
    file_name = getattr(input_image, "name", None) or "kamera.jpg"
    settings_key = (
        hash(file_bytes),
        mode_map[mode_label],
        use_yolo_assist,
        use_enhance,
    )
    pil_rgb = ImageOps.exif_transpose(Image.open(input_image)).convert("RGB")
    cached = st.session_state.get("last_result")
    has_result = cached is not None and cached.get("key") == settings_key

    effective_detections = []
    excluded_by_user = 0
    display_annotated = None
    if has_result:
        overrides_for_key = st.session_state["overrides"].get(settings_key, {})
        for idx, d in enumerate(cached["detections"]):
            choice = overrides_for_key.get(idx, d["nominal"])
            if choice == "bukan_koin":
                excluded_by_user += 1
                continue
            item = dict(d)
            if idx in overrides_for_key:
                item["nominal"] = choice
                item["value"] = NOMINAL_VALUES[choice]
                item["corrected"] = choice != d["nominal"]
            effective_detections.append(item)
        display_annotated = (
            annotate_coins(pil_rgb, effective_detections)
            if overrides_for_key
            else cached["annotated"]
        )

    col_left, col_right = st.columns([1.22, 1], gap="large")

    with col_left:
        a1, a2, a3 = st.columns([1.15, 1, 1], gap="small")
        analyze_clicked = a1.button(
            "Hitung Ulang",
            type="primary",
            use_container_width=True,
            disabled=not models_ready,
            key="btn_analyze",
        )
        a2.button(
            "Hapus Foto",
            use_container_width=True,
            on_click=reset_uploader,
            key="btn_reset",
        )
        if has_result:
            a3.download_button(
                "Unduh Gambar",
                data=image_to_png_bytes(display_annotated),
                file_name=f"coincount_{os.path.splitext(file_name)[0]}.png",
                mime="image/png",
                use_container_width=True,
                key="btn_download_img",
            )
        else:
            a3.button(
                "Unduh Gambar",
                use_container_width=True,
                disabled=True,
                key="btn_download_img_disabled",
            )

        if (analyze_clicked or not has_result) and models_ready:
            cls_model, det_model = load_cached_models(CLS_MODEL_PATH, DET_MODEL_PATH)
            with st.spinner("Sedang mendeteksi dan menghitung koin..."):
                annotated_img, detections, filtered_items = count_coins(
                    pil_rgb=pil_rgb,
                    cls_model=cls_model,
                    det_model=det_model,
                    mode=mode_map[mode_label],
                    use_yolo_assist=use_yolo_assist,
                    use_enhance=use_enhance,
                )
            st.session_state["last_result"] = {
                "key": settings_key,
                "filename": file_name,
                "annotated": annotated_img,
                "detections": detections,
                "filtered": filtered_items,
            }
            st.session_state["overrides"].pop(settings_key, None)
            st.rerun()

        if has_result:
            view_opt = st.segmented_control(
                "Tampilan gambar",
                options=["Hasil Deteksi", "Foto Asli"],
                default="Hasil Deteksi",
                label_visibility="collapsed",
                key="view_mode_seg",
            )
            st.image(pil_rgb if view_opt == "Foto Asli" else display_annotated, use_container_width=True)
        else:
            st.image(pil_rgb, use_container_width=True)

    with col_right:
        if has_result:
            filtered_items = cached["filtered"]
            total_value = sum(d["value"] for d in effective_detections)
            total_coins = len(effective_detections)
            counts = Counter(d["nominal"] for d in effective_detections)
            st.markdown(
                render_results_panel(
                    total_coins,
                    total_value,
                    counts,
                    effective_detections,
                    len(filtered_items) + excluded_by_user,
                    NOMINAL_VALUES,
                    format_rupiah,
                ),
                unsafe_allow_html=True,
            )
            if total_coins > 0:
                st.download_button(
                    "Unduh Rincian (CSV)",
                    data=build_csv_bytes(counts, total_coins, total_value),
                    file_name=f"coincount_{os.path.splitext(file_name)[0]}.csv",
                    mime="text/csv",
                    use_container_width=True,
                    key="btn_download_csv",
                )

    if has_result:
        cls_items = [
            (idx, d) for idx, d in enumerate(cached["detections"]) if d.get("sumber") == "cls"
        ]
        if cls_items:
            st.markdown(
                render_alert(
                    "warning",
                    f"Koreksi Nominal — {len(cls_items)} koin dari model klasifikasi (perlu dicek)",
                    "Ubah pilihan di bawah jika nominal hasil klasifikasi kurang tepat atau bukan koin; total dan gambar hasil akan dihitung ulang otomatis.",
                ),
                unsafe_allow_html=True,
            )
            overrides_for_key = dict(st.session_state["overrides"].get(settings_key, {}))
            options = ["100", "200", "500", "1000", "bukan_koin"]
            ccols = st.columns(min(4, len(cls_items)), gap="medium")
            changed = False
            for pos, (orig_idx, d) in enumerate(cls_items):
                with ccols[pos % len(ccols)]:
                    st.image(d["crop"], use_container_width=True)
                    current_val = overrides_for_key.get(orig_idx, d["nominal"])
                    if current_val == "bukan_koin":
                        badge = '<span class="cc-pill danger">Dihapus</span>'
                    elif orig_idx in overrides_for_key and current_val != d["nominal"]:
                        badge = '<span class="cc-pill success">Dikoreksi</span>'
                    else:
                        badge = '<span class="cc-pill warning">Perlu dicek</span>'
                    st.markdown(
                        f'<div class="cc-check-card-meta"><span>Koin #{orig_idx + 1}</span>{badge}</div>',
                        unsafe_allow_html=True,
                    )
                    new_val = st.selectbox(
                        f"Nominal koin #{orig_idx + 1}",
                        options=options,
                        index=options.index(current_val),
                        format_func=format_override_option,
                        key=f"fix_{hash(settings_key)}_{orig_idx}",
                        label_visibility="collapsed",
                    )
                    if new_val != current_val:
                        overrides_for_key[orig_idx] = new_val
                        changed = True
            if changed:
                st.session_state["overrides"][settings_key] = overrides_for_key
                st.rerun()

    if has_result and show_debug:
        detections = effective_detections
        filtered_items = cached["filtered"]
        dtab_ok, dtab_rej = st.tabs(
            [f"Terhitung ({len(detections)})", f"Dibuang ({len(filtered_items)})"]
        )
        with dtab_ok:
            if detections:
                dcols = st.columns(min(5, len(detections)))
                for i, d in enumerate(detections):
                    with dcols[i % len(dcols)]:
                        sumber_lbl = d.get("sumber", d["source"])
                        conf_lbl = f" ({d['cls_conf']*100:.0f}%)" if d.get("cls_conf") is not None else ""
                        st.image(
                            d["crop"],
                            caption=f"Rp{d['nominal']}{conf_lbl} · {sumber_lbl}",
                            use_container_width=True,
                        )
            else:
                st.markdown(
                    render_alert("warning", "Tidak ada koin terhitung", "Tidak ada potongan koin yang lolos klasifikasi."),
                    unsafe_allow_html=True,
                )
        with dtab_rej:
            if filtered_items:
                fcols = st.columns(min(5, len(filtered_items)))
                for i, item in enumerate(filtered_items):
                    with fcols[i % len(fcols)]:
                        conf_lbl = f" ({item['cls_conf']*100:.0f}%)" if item.get("cls_conf") is not None else ""
                        st.image(
                            item["crop"],
                            caption=f"{item['cls_name']}{conf_lbl} · {item['source']}",
                            use_container_width=True,
                        )
            else:
                st.markdown(
                    render_alert("info", "Tidak ada kandidat dibuang", "Semua kandidat lingkaran lolos tahap verifikasi."),
                    unsafe_allow_html=True,
                )

with st.expander("Pengaturan lanjutan (opsional)", expanded=False):
    s1, s2 = st.columns([1.2, 1], gap="medium")
    with s1:
        st.radio(
            "Kepekaan deteksi",
            options=["Normal", "Lebih sensitif", "Lebih ketat"],
            key="mode_deteksi",
            horizontal=True,
        )
    with s2:
        st.checkbox(
            "Koreksi cahaya, masking & TTA 4-arah",
            value=True,
            key="use_enhance",
        )
        st.checkbox(
            "Utamakan deteksi best_det.pt (cegah lingkaran palsu di teks/latar)",
            value=True,
            key="use_yolo_assist",
        )
        st.checkbox(
            "Tampilkan potongan koin (mode pengujian)",
            value=False,
            key="show_debug",
        )

st.markdown(render_upload_highlights(), unsafe_allow_html=True)
st.markdown(render_editorial_features(), unsafe_allow_html=True)
st.markdown(render_howto_card(), unsafe_allow_html=True)
st.markdown(render_capabilities_and_coins(assets), unsafe_allow_html=True)
st.markdown(render_faq(), unsafe_allow_html=True)
st.markdown(render_footer(models_ready, assets["wordmark"]), unsafe_allow_html=True)
st.iframe(SCROLLSPY_HTML, height=1, width=1)
