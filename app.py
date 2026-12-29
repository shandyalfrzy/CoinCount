import os
from collections import Counter

import streamlit as st
from PIL import Image, ImageOps

from detector import (
    CLS_MODEL_PATH,
    DET_MODEL_PATH,
    NOMINAL_VALUES,
    count_coins,
    format_rupiah,
    load_models,
)
from ui_components import (
    image_to_data_uri,
    load_styles,
    render_detect_header,
    render_footer,
    render_hero,
    render_how_it_works,
    render_navbar,
    render_promo,
    render_results_panel,
    render_strip,
    render_supported_coins,
)

st.set_page_config(
    page_title="CoinCount — Penghitung Koin Rupiah",
    page_icon="assets/coin_500.jpg",
    layout="wide",
    initial_sidebar_state="collapsed",
)


@st.cache_resource
def load_cached_models(cls_path: str, det_path: str):
    return load_models(cls_path, det_path)


@st.cache_data
def load_assets() -> dict:
    return {
        "hero": image_to_data_uri("hero.jpg"),
        "coin_100": image_to_data_uri("coin_100.jpg"),
        "coin_200": image_to_data_uri("coin_200.jpg"),
        "coin_500": image_to_data_uri("coin_500.jpg"),
        "coin_1000": image_to_data_uri("coin_1000.jpg"),
        "promo": image_to_data_uri("promo.jpg"),
    }


def reset_uploader():
    st.session_state["upload_nonce"] = st.session_state.get("upload_nonce", 0) + 1
    st.session_state["last_result"] = None


if "upload_nonce" not in st.session_state:
    st.session_state["upload_nonce"] = 0
if "last_result" not in st.session_state:
    st.session_state["last_result"] = None

assets = load_assets()

st.markdown(load_styles(), unsafe_allow_html=True)
st.markdown(render_navbar(), unsafe_allow_html=True)
st.markdown(render_hero(assets), unsafe_allow_html=True)

st.markdown(render_detect_header(), unsafe_allow_html=True)

models_ready = os.path.exists(CLS_MODEL_PATH)
if not models_ready:
    st.error(
        f"File model `{CLS_MODEL_PATH}` tidak ditemukan. "
        "Pastikan file berada di folder yang sama dengan `app.py`."
    )

nonce = st.session_state["upload_nonce"]
tab_upload, tab_cam = st.tabs(["Unggah Foto", "Gunakan Kamera"])
with tab_upload:
    uploaded_file = st.file_uploader(
        "Seret & lepas foto koin Rupiah di sini",
        type=["jpg", "jpeg", "png", "webp"],
        key=f"uploader_{nonce}",
        label_visibility="collapsed",
    )
with tab_cam:
    cam_file = st.camera_input(
        "Arahkan kamera lurus ke koin lalu jepret",
        key=f"camera_{nonce}",
    )

input_image = cam_file if cam_file is not None else uploaded_file

mode_label = st.session_state.get("mode_deteksi", "Normal")
mode_map = {
    "Normal": "normal",
    "Lebih sensitif": "sensitif",
    "Lebih ketat": "ketat",
}
use_yolo_assist = st.session_state.get("use_yolo_assist", True)
use_enhance = st.session_state.get("use_enhance", True)
show_debug = st.session_state.get("show_debug", False)

if input_image is not None:
    file_bytes = input_image.getvalue()
    settings_key = (
        hash(file_bytes),
        mode_map[mode_label],
        use_yolo_assist,
        use_enhance,
    )
    pil_rgb = ImageOps.exif_transpose(Image.open(input_image)).convert("RGB")

    cached = st.session_state.get("last_result")
    has_result = cached is not None and cached.get("key") == settings_key

    col_left, col_right = st.columns([1.22, 1], gap="large")

    with col_left:
        if has_result:
            st.image(cached["annotated"], use_container_width=True)
        else:
            st.image(pil_rgb, use_container_width=True)

    with col_right:
        b1, b2 = st.columns(2)
        analyze_clicked = b1.button(
            "Hitung Koin",
            type="primary",
            use_container_width=True,
            disabled=not models_ready,
            key="btn_analyze",
        )
        b2.button(
            "Ganti Foto",
            use_container_width=True,
            on_click=reset_uploader,
            key="btn_reset",
        )

        if (analyze_clicked or not has_result) and models_ready:
            cls_model, det_model = load_cached_models(CLS_MODEL_PATH, DET_MODEL_PATH)
            with st.spinner("Sedang menghitung koin..."):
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
                "annotated": annotated_img,
                "detections": detections,
                "filtered": filtered_items,
            }
            st.rerun()

        if has_result:
            detections = cached["detections"]
            total_value = sum(d["value"] for d in detections)
            total_coins = len(detections)
            counts = Counter(d["nominal"] for d in detections)
            st.markdown(
                render_results_panel(total_coins, total_value, counts, NOMINAL_VALUES, format_rupiah),
                unsafe_allow_html=True,
            )

    if has_result and show_debug:
        detections = cached["detections"]
        filtered_items = cached["filtered"]
        st.subheader("Detail Pengujian")
        if detections:
            st.write(f"Terhitung ({len(detections)}):")
            dcols = st.columns(min(5, len(detections)))
            for i, d in enumerate(detections):
                with dcols[i % len(dcols)]:
                    st.image(
                        d["crop"],
                        caption=f"1) Rp{d['nominal']} ({d['cls_conf']:.2f}) | 2) {d['cls2']} | {d['source']}",
                        use_container_width=True,
                    )
        if filtered_items:
            st.write(f"Dibuang Tahap 2 ({len(filtered_items)}):")
            fcols = st.columns(min(5, len(filtered_items)))
            for i, item in enumerate(filtered_items):
                with fcols[i % len(fcols)]:
                    st.image(
                        item["crop"],
                        caption=f"1) {item['cls_name']} ({item['cls_conf']:.2f}) | 2) {item['cls2']} | {item['source']}",
                        use_container_width=True,
                    )

with st.expander("Pengaturan lanjutan (opsional)", expanded=False):
    st.radio(
        "Kepekaan deteksi",
        options=["Normal", "Lebih sensitif", "Lebih ketat"],
        key="mode_deteksi",
        horizontal=True,
    )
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

st.markdown(render_strip(), unsafe_allow_html=True)
st.markdown(render_supported_coins(assets), unsafe_allow_html=True)
st.markdown(render_how_it_works(assets), unsafe_allow_html=True)
st.markdown(render_promo(assets), unsafe_allow_html=True)
st.markdown(render_footer(), unsafe_allow_html=True)
