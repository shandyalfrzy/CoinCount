import base64
from io import BytesIO
from pathlib import Path

from PIL import Image

ASSETS_DIR = Path(__file__).parent / "assets"

DOT_COLORS = {
    "1000": "#C0392B",
    "500": "#D4A000",
    "200": "#27AE60",
    "100": "#2980B9",
}

ICON_CHECK_MINI = (
    '<svg width="12" height="12" viewBox="0 0 24 24" fill="none" '
    'stroke="currentColor" stroke-width="3" stroke-linecap="round" stroke-linejoin="round">'
    '<polyline points="20 6 9 17 4 12"/>'
    '</svg>'
)

ICON_CHEVRON_DOWN = (
    '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" '
    'stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round">'
    '<polyline points="6 9 12 15 18 9"/>'
    '</svg>'
)

ICON_INFO = (
    '<svg width="17" height="17" viewBox="0 0 24 24" fill="none" '
    'stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">'
    '<circle cx="12" cy="12" r="10"/><line x1="12" y1="16" x2="12" y2="12"/>'
    '<line x1="12" y1="8" x2="12.01" y2="8"/>'
    '</svg>'
)

ICON_WARN = (
    '<svg width="17" height="17" viewBox="0 0 24 24" fill="none" '
    'stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">'
    '<path d="M10.29 3.86L1.82 18a2 2 0 0 0 1.71 3h16.94a2 2 0 0 0 1.71-3L13.71 3.86a2 2 0 0 0-3.42 0z"/>'
    '<line x1="12" y1="9" x2="12" y2="13"/><line x1="12" y1="17" x2="12.01" y2="17"/>'
    '</svg>'
)

ICON_DANGER = (
    '<svg width="17" height="17" viewBox="0 0 24 24" fill="none" '
    'stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">'
    '<circle cx="12" cy="12" r="10"/><line x1="15" y1="9" x2="9" y2="15"/>'
    '<line x1="9" y1="9" x2="15" y2="15"/>'
    '</svg>'
)

ICON_SUCCESS = (
    '<svg width="17" height="17" viewBox="0 0 24 24" fill="none" '
    'stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">'
    '<path d="M22 11.08V12a10 10 0 1 1-5.93-9.14"/>'
    '<polyline points="22 4 12 14.01 9 11.01"/>'
    '</svg>'
)

ICON_BOLT = (
    '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" '
    'stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">'
    '<polygon points="13 2 3 14 12 14 11 22 21 10 12 10 13 2"/>'
    '</svg>'
)

ICON_DEVICE = (
    '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" '
    'stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">'
    '<rect x="2" y="4" width="20" height="13" rx="2"/><line x1="8" y1="21" x2="16" y2="21"/>'
    '<line x1="12" y1="17" x2="12" y2="21"/>'
    '</svg>'
)

ICON_LAYERS = (
    '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" '
    'stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">'
    '<polygon points="12 2 2 7 12 12 22 7 12 2"/>'
    '<polyline points="2 17 12 22 22 17"/><polyline points="2 12 12 17 22 12"/>'
    '</svg>'
)

ICON_SUN = (
    '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" '
    'stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">'
    '<circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.93 4.93l1.41 1.41M17.66 17.66l1.41 1.41M2 12h2M20 12h2"/>'
    '</svg>'
)

ICON_CAMERA = (
    '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" '
    'stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">'
    '<path d="M23 19a2 2 0 0 1-2 2H3a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2h4l2-3h6l2 3h4a2 2 0 0 1 2 2z"/>'
    '<circle cx="12" cy="13" r="4"/>'
    '</svg>'
)

ICON_DOWNLOAD = (
    '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" '
    'stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">'
    '<path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/>'
    '<polyline points="7 10 12 15 17 10"/><line x1="12" y1="15" x2="12" y2="3"/>'
    '</svg>'
)

ALERT_ICONS = {
    "info": ICON_INFO,
    "warning": ICON_WARN,
    "danger": ICON_DANGER,
    "success": ICON_SUCCESS,
}

ILLU_DETECT = (
    '<svg viewBox="0 0 420 310" fill="none" xmlns="http://www.w3.org/2000/svg">'
    '<rect x="128" y="28" width="210" height="210" rx="34" transform="rotate(14 128 28)" fill="#E5F0E8"/>'
    '<rect x="52" y="132" width="150" height="142" rx="26" transform="rotate(-12 52 132)" fill="#EEF4F0"/>'
    '<path d="M294 42v12M288 48h12" stroke="#D97706" stroke-width="3" stroke-linecap="round"/>'
    '<path d="M84 86l4 4m0-4l-4 4" stroke="#4D966B" stroke-width="2.6" stroke-linecap="round"/>'
    '<circle cx="348" cy="208" r="6" stroke="#D97706" stroke-width="2.8"/>'
    '<circle cx="116" cy="54" r="5" stroke="#2563EB" stroke-width="2.4"/>'
    '<path d="M326 244l6 6m0-6l-6 6" stroke="#2563EB" stroke-width="2.4" stroke-linecap="round"/>'
    '<rect x="126" y="74" width="168" height="168" rx="18" fill="#FFFFFF" stroke="#245C40" stroke-width="3" stroke-dasharray="9 7"/>'
    '<rect x="148" y="96" width="124" height="124" rx="14" fill="#F2F7F4"/>'
    '<circle cx="188" cy="140" r="24" fill="#FDE68A" stroke="#D4A000" stroke-width="3"/>'
    '<text x="188" y="145" text-anchor="middle" fill="#92400E" font-family="Manrope,sans-serif" font-size="11" font-weight="800">500</text>'
    '<circle cx="232" cy="178" r="26" fill="#FEE2E2" stroke="#C0392B" stroke-width="3"/>'
    '<text x="232" y="183" text-anchor="middle" fill="#991B1B" font-family="Manrope,sans-serif" font-size="10" font-weight="800">1.000</text>'
    '<circle cx="184" cy="188" r="19" fill="#DBEAFE" stroke="#2980B9" stroke-width="2.8"/>'
    '<text x="184" y="192" text-anchor="middle" fill="#1E40AF" font-family="Manrope,sans-serif" font-size="9.5" font-weight="800">100</text>'
    '<rect x="96" y="128" width="60" height="26" rx="8" fill="#245C40"/>'
    '<text x="126" y="145" text-anchor="middle" fill="#FFFFFF" font-family="Manrope,sans-serif" font-size="11" font-weight="800">AI</text>'
    '<path d="M254 96h18v18M166 220h-18v-18" stroke="#245C40" stroke-width="3.5" stroke-linecap="round" stroke-linejoin="round"/>'
    '<path d="M286 76l-18 18m0-12v12h12" stroke="#245C40" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>'
    '</svg>'
)

ILLU_CLASSIFY = (
    '<svg viewBox="0 0 420 310" fill="none" xmlns="http://www.w3.org/2000/svg">'
    '<rect x="64" y="34" width="204" height="196" rx="34" transform="rotate(-9 64 34)" fill="#E5F0E8"/>'
    '<rect x="192" y="114" width="166" height="162" rx="30" transform="rotate(11 192 114)" fill="#EEF4F0"/>'
    '<path d="M132 54v11M126.5 59.5h11" stroke="#D97706" stroke-width="2.8" stroke-linecap="round"/>'
    '<circle cx="312" cy="74" r="5" stroke="#2563EB" stroke-width="2.4"/>'
    '<circle cx="300" cy="242" r="5.5" stroke="#D97706" stroke-width="2.6"/>'
    '<path d="M76 228l5 5m0-5l-5 5" stroke="#4D966B" stroke-width="2.5" stroke-linecap="round"/>'
    '<rect x="148" y="64" width="144" height="172" rx="16" fill="#B8D8C2"/>'
    '<rect x="136" y="76" width="144" height="172" rx="16" fill="#D4E8DA"/>'
    '<rect x="124" y="88" width="144" height="172" rx="16" fill="#FFFFFF" stroke="#245C40" stroke-width="2.5"/>'
    '<rect x="148" y="116" width="96" height="10" rx="5" fill="#E5F0E8"/>'
    '<rect x="148" y="138" width="76" height="8" rx="4" fill="#27AE60"/>'
    '<rect x="148" y="160" width="92" height="8" rx="4" fill="#D4A000"/>'
    '<rect x="148" y="182" width="64" height="8" rx="4" fill="#C0392B"/>'
    '<rect x="148" y="204" width="84" height="8" rx="4" fill="#2980B9"/>'
    '<path d="M142 194l-42 42" stroke="#1B4731" stroke-width="11" stroke-linecap="round"/>'
    '<circle cx="176" cy="160" r="46" fill="#E5F0E8" fill-opacity="0.72" stroke="#245C40" stroke-width="7"/>'
    '<circle cx="176" cy="160" r="34" fill="#4D966B" fill-opacity="0.18"/>'
    '<path d="M161 161l10 10 22-24" stroke="#245C40" stroke-width="5.5" stroke-linecap="round" stroke-linejoin="round"/>'
    '<rect x="282" y="118" width="44" height="82" rx="10" fill="#245C40" transform="rotate(14 282 118)"/>'
    '<circle cx="299" cy="144" r="10" fill="#FDE68A"/>'
    '<circle cx="292" cy="172" r="10" fill="#FFFFFF" fill-opacity="0.9"/>'
    '</svg>'
)

ILLU_RESULTS = (
    '<svg viewBox="0 0 420 310" fill="none" xmlns="http://www.w3.org/2000/svg">'
    '<rect x="164" y="24" width="194" height="194" rx="34" transform="rotate(14 164 24)" fill="#E5F0E8"/>'
    '<rect x="52" y="116" width="144" height="148" rx="28" transform="rotate(-14 52 116)" fill="#EEF4F0"/>'
    '<ellipse cx="210" cy="244" rx="134" ry="12" fill="#C9DDD0"/>'
    '<path d="M320 56v11M314.5 61.5h11" stroke="#D97706" stroke-width="2.8" stroke-linecap="round"/>'
    '<path d="M162 46l5 5m0-5l-5 5" stroke="#2563EB" stroke-width="2.4" stroke-linecap="round"/>'
    '<circle cx="352" cy="110" r="5" stroke="#4D966B" stroke-width="2.4"/>'
    '<rect x="96" y="106" width="228" height="130" rx="14" fill="#245C40"/>'
    '<rect x="108" y="118" width="204" height="106" rx="8" fill="#FFFFFF"/>'
    '<rect x="74" y="226" width="272" height="16" rx="8" fill="#4D966B"/>'
    '<rect x="122" y="132" width="110" height="12" rx="6" fill="#E5F0E8"/>'
    '<rect x="122" y="154" width="84" height="8" rx="4" fill="#D4A000"/>'
    '<rect x="122" y="170" width="98" height="8" rx="4" fill="#27AE60"/>'
    '<rect x="122" y="186" width="66" height="8" rx="4" fill="#C0392B"/>'
    '<rect x="242" y="132" width="56" height="62" rx="10" fill="#E5F0E8"/>'
    '<text x="270" y="160" text-anchor="middle" fill="#245C40" font-family="Manrope,sans-serif" font-size="13" font-weight="800">Rp4rb</text>'
    '<text x="270" y="177" text-anchor="middle" fill="#4D966B" font-family="Manrope,sans-serif" font-size="9.5" font-weight="700">8 koin</text>'
    '<circle cx="210" cy="186" r="24" fill="#2563EB" stroke="#FFFFFF" stroke-width="3"/>'
    '<path d="M210 175v18M202 186l8 8 8-8" stroke="#FFFFFF" stroke-width="3.2" stroke-linecap="round" stroke-linejoin="round"/>'
    '<rect x="72" y="72" width="76" height="54" rx="12" fill="#DC2626"/>'
    '<path d="M90 126l-6 12 16-12" fill="#DC2626"/>'
    '<circle cx="96" cy="99" r="9" fill="#FFFFFF"/>'
    '<circle cx="110" cy="99" r="9" fill="#FEE2E2"/>'
    '<circle cx="124" cy="99" r="9" fill="#FFFFFF"/>'
    '<g transform="rotate(11 286 92)">'
    '<rect x="256" y="64" width="66" height="50" rx="9" fill="#FDE68A" stroke="#D97706" stroke-width="2"/>'
    '<path d="M256 72l33 24 33-24" stroke="#D97706" stroke-width="2.2" fill="none"/>'
    '<rect x="273" y="48" width="32" height="30" rx="5" fill="#FFFFFF" stroke="#245C40" stroke-width="1.8"/>'
    '<path d="M281 63l5 5 11-11" stroke="#245C40" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/>'
    '</g>'
    '</svg>'
)

ILLU_APP_PREVIEW = (
    '<svg viewBox="0 0 420 260" fill="none" xmlns="http://www.w3.org/2000/svg">'
    '<rect x="14" y="14" width="392" height="232" rx="16" fill="#FFFFFF" stroke="#D2E5D7" stroke-width="1.5"/>'
    '<rect x="14" y="14" width="392" height="32" rx="16" fill="#F4F7F5"/>'
    '<rect x="14" y="34" width="392" height="12" fill="#F4F7F5"/>'
    '<circle cx="34" cy="30" r="4.5" fill="#DC2626"/>'
    '<circle cx="48" cy="30" r="4.5" fill="#D97706"/>'
    '<circle cx="62" cy="30" r="4.5" fill="#27AE60"/>'
    '<rect x="86" y="23" width="120" height="14" rx="7" fill="#E5F0E8"/>'
    '<rect x="34" y="64" width="204" height="162" rx="12" fill="#F4F7F5" stroke="#CBD6CE" stroke-width="1.2"/>'
    '<circle cx="94" cy="122" r="24" fill="#FEE2E2" stroke="#C0392B" stroke-width="3"/>'
    '<rect x="74" y="88" width="40" height="14" rx="4" fill="#C0392B"/>'
    '<text x="94" y="98" text-anchor="middle" fill="#FFFFFF" font-family="Manrope,sans-serif" font-size="8" font-weight="800">Rp1.000</text>'
    '<circle cx="174" cy="126" r="22" fill="#FEF3C7" stroke="#D4A000" stroke-width="3"/>'
    '<rect x="156" y="94" width="36" height="14" rx="4" fill="#D4A000"/>'
    '<text x="174" y="104" text-anchor="middle" fill="#242A27" font-family="Manrope,sans-serif" font-size="8" font-weight="800">Rp500</text>'
    '<circle cx="122" cy="182" r="20" fill="#DCFCE7" stroke="#27AE60" stroke-width="3"/>'
    '<rect x="104" y="152" width="36" height="14" rx="4" fill="#27AE60"/>'
    '<text x="122" y="162" text-anchor="middle" fill="#FFFFFF" font-family="Manrope,sans-serif" font-size="8" font-weight="800">Rp200</text>'
    '<circle cx="192" cy="188" r="18" fill="#DBEAFE" stroke="#2980B9" stroke-width="3"/>'
    '<rect x="175" y="160" width="34" height="14" rx="4" fill="#2980B9"/>'
    '<text x="192" y="170" text-anchor="middle" fill="#FFFFFF" font-family="Manrope,sans-serif" font-size="8" font-weight="800">Rp100</text>'
    '<rect x="256" y="64" width="130" height="58" rx="12" fill="#E5F0E8"/>'
    '<text x="270" y="84" fill="#245C40" font-family="Manrope,sans-serif" font-size="8.5" font-weight="700">TOTAL NILAI</text>'
    '<text x="270" y="108" fill="#245C40" font-family="Manrope,sans-serif" font-size="18" font-weight="800">Rp1.800</text>'
    '<rect x="256" y="134" width="130" height="54" rx="10" fill="#FAFAF8" stroke="#E5EAE6"/>'
    '<circle cx="272" cy="150" r="4" fill="#C0392B"/>'
    '<rect x="282" y="147" width="44" height="6" rx="3" fill="#CBD6CE"/>'
    '<rect x="352" y="147" width="22" height="6" rx="3" fill="#242A27"/>'
    '<circle cx="272" cy="166" r="4" fill="#D4A000"/>'
    '<rect x="282" y="163" width="38" height="6" rx="3" fill="#CBD6CE"/>'
    '<rect x="352" y="163" width="22" height="6" rx="3" fill="#242A27"/>'
    '<circle cx="272" cy="180" r="4" fill="#27AE60"/>'
    '<rect x="282" y="177" width="42" height="6" rx="3" fill="#CBD6CE"/>'
    '<rect x="352" y="177" width="22" height="6" rx="3" fill="#242A27"/>'
    '<rect x="256" y="198" width="130" height="28" rx="8" fill="#245C40"/>'
    '<text x="321" y="216" text-anchor="middle" fill="#FFFFFF" font-family="Manrope,sans-serif" font-size="9.5" font-weight="700">Unduh Hasil (PNG)</text>'
    '</svg>'
)


def image_to_data_uri(filename: str, trim: bool = False) -> str:
    path = ASSETS_DIR / filename
    if not path.exists():
        return ""
    ext = path.suffix.lower().lstrip(".")
    if trim and ext == "png":
        with Image.open(path) as img:
            rgba = img.convert("RGBA")
            bbox = rgba.getchannel("A").point(lambda a: 255 if a > 10 else 0).getbbox()
            if bbox:
                rgba = rgba.crop(bbox)
            buf = BytesIO()
            rgba.save(buf, format="PNG")
            b64 = base64.b64encode(buf.getvalue()).decode("ascii")
        return f"data:image/png;base64,{b64}"
    mime = "jpeg" if ext in ("jpg", "jpeg") else ext
    b64 = base64.b64encode(path.read_bytes()).decode("ascii")
    return f"data:image/{mime};base64,{b64}"


def load_styles() -> str:
    css_path = Path(__file__).parent / "styles.css"
    return f"<style>{css_path.read_text(encoding='utf-8')}</style>"


def render_navbar(models_ready: bool, wordmark_uri: str = "") -> str:
    status = (
        '<span class="cc-pill success">Siap</span>'
        if models_ready
        else '<span class="cc-pill danger">Offline</span>'
    )
    brand_html = (
        f'<img class="cc-brand-wordmark" src="{wordmark_uri}" alt="CoinCount"/>'
        if wordmark_uri
        else '<span>CoinCount</span>'
    )
    arrow_svg = (
        '<svg width="13" height="13" viewBox="0 0 24 24" fill="none" '
        'stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round">'
        '<line x1="5" y1="12" x2="19" y2="12"/><polyline points="12 5 19 12 12 19"/></svg>'
    )
    return (
        '<div class="cc-nav-wrap" id="cc-navbar">'
        '<nav class="cc-nav">'
        f'<a class="cc-brand" href="#upload">{brand_html}</a>'
        '<div class="cc-nav-links">'
        '<a href="#upload" data-section="upload" class="active">Hitung</a>'
        '<a href="#features" data-section="features">Fitur</a>'
        '<a href="#how-it-works" data-section="how-it-works">Cara Kerja</a>'
        '<a href="#supported-coins" data-section="supported-coins">Jenis Koin</a>'
        '<a href="#faq" data-section="faq">FAQ</a>'
        '</div>'
        '<span class="cc-nav-mobile-section" id="cc-active-label">Hitung</span>'
        f'<div class="cc-nav-right">{status}<a class="cc-nav-cta" href="#upload"><span class="cc-cta-full">Mulai Hitung</span>{arrow_svg}</a></div>'
        '</nav>'
        '<div class="cc-scroll-progress" id="cc-scroll-bar"></div>'
        '</div>'
    )


def render_tool_header() -> str:
    return (
        '<div id="upload" class="cc-tool-head">'
        '<h1 class="cc-tool-title">Hitung Koin Rupiah Gratis</h1>'
        '<p class="cc-tool-subtitle">Unggah foto atau gunakan kamera untuk mendeteksi pecahan dan menghitung total uang koin otomatis.</p>'
        '</div>'
    )


def render_alert(kind: str, title: str, message: str) -> str:
    icon = ALERT_ICONS.get(kind, ICON_INFO)
    return (
        f'<div class="cc-alert {kind}">'
        f'<span class="cc-alert-icon">{icon}</span>'
        f'<div class="cc-alert-body"><strong>{title}</strong>{message}</div>'
        '</div>'
    )


def render_upload_highlights() -> str:
    checks = [
        "Deteksi otomatis cepat & akurat berbasis AI 2-tahap",
        "Mendukung pecahan koin Rp100, Rp200, Rp500 & Rp1.000",
        "Langsung berjalan di browser tanpa instalasi aplikasi",
    ]
    items = "".join(
        f'<div class="cc-check-item"><span class="cc-check-badge">{ICON_CHECK_MINI}</span><span>{text}</span></div>'
        for text in checks
    )
    return (
        '<div class="cc-upload-meta">'
        '<p class="cc-upload-desc">'
        'Hitung uang receh jadi lebih cepat, rapi, dan bebas salah hitung. '
        'Cukup unggah foto koin dari atas atau jepret lewat kamera — CoinCount menampilkan label tiap keping, rincian pecahan, dan total Rupiah dalam hitungan detik.'
        '</p>'
        f'<div class="cc-check-list">{items}</div>'
        '</div>'
    )


def render_results_panel(
    total_coins: int,
    total_value: int,
    counts: dict,
    detections: list,
    filtered_count: int,
    nominal_values: dict,
    format_rupiah,
) -> str:
    if total_coins == 0:
        alert = render_alert(
            "warning",
            "Belum ada koin terdeteksi",
            "Pastikan foto lurus dari atas dengan cahaya terang, atau coba ubah kepekaan ke mode Lebih sensitif.",
        )
        filtered_note = (
            render_alert(
                "info",
                f"{filtered_count} kandidat dibuang filter AI",
                "Aktifkan 'Tampilkan potongan koin' di Pengaturan Deteksi untuk memeriksa kandidat yang ditolak.",
            )
            if filtered_count > 0
            else ""
        )
        return (
            '<div class="cc-result-card">'
            '<div class="cc-kpi-grid">'
            '<div class="cc-kpi"><p class="cc-kpi-label">Total Nilai</p><p class="cc-kpi-value">Rp0</p></div>'
            '<div class="cc-kpi"><p class="cc-kpi-label">Total Koin</p><p class="cc-kpi-value">0</p></div>'
            '<div class="cc-kpi warning"><p class="cc-kpi-label">Status</p><p class="cc-kpi-value">Kosong</p></div>'
            '</div>'
            f'{alert}{filtered_note}'
            '</div>'
        )

    needs_check_count = sum(
        1 for d in detections if d.get("sumber") == "cls" and not d.get("corrected", False)
    )
    ocr_count = sum(1 for d in detections if d.get("sumber") == "ocr")
    has_ocr_mode = ocr_count > 0 or any(d.get("cls_conf") is None for d in detections)

    if has_ocr_mode:
        if needs_check_count > 0:
            kpi3_cls = "warning"
            kpi3_label = "Perlu Dicek"
            kpi3_value = str(needs_check_count)
            head_pill = f'<span class="cc-pill warning">{needs_check_count} Perlu Dicek</span>'
        else:
            kpi3_cls = "success"
            kpi3_label = "Dari OCR"
            kpi3_value = f"{ocr_count}/{total_coins}"
            head_pill = '<span class="cc-pill success">Selesai Dihitung</span>'
    else:
        conf_vals = [d["cls_conf"] for d in detections if d.get("cls_conf") is not None]
        avg_conf = (sum(conf_vals) / len(conf_vals)) if conf_vals else 0.0
        kpi3_cls = "success" if avg_conf >= 0.75 else ("warning" if avg_conf >= 0.55 else "danger")
        kpi3_label = "Akurasi Avg"
        kpi3_value = f"{avg_conf * 100:.0f}%"
        head_pill = (
            f'<span class="cc-pill warning">{needs_check_count} Perlu Dicek</span>'
            if needs_check_count > 0
            else '<span class="cc-pill success">Selesai Dihitung</span>'
        )

    alerts_html = ""
    if needs_check_count > 0:
        alerts_html += render_alert(
            "warning",
            f"{needs_check_count} koin perlu dicek",
            "Nominal ditentukan oleh model klasifikasi (bukan OCR). Periksa atau koreksi di panel bawah agar total akurat.",
        )
    if filtered_count > 0:
        alerts_html += render_alert(
            "info",
            f"{filtered_count} kandidat non-koin dibuang",
            "Kandidat tidak dikenali sebagai nominal Rupiah yang valid sehingga tidak dihitung.",
        )

    rows = []
    for nom in ("1000", "500", "200", "100"):
        qty = counts.get(nom, 0)
        if qty > 0:
            subtotal = qty * nominal_values[nom]
            pct = int(round((qty / total_coins) * 100))
            color = DOT_COLORS[nom]
            rows.append(
                '<div class="cc-breakdown-item">'
                '<div class="cc-breakdown-row">'
                f'<span class="cc-row-left"><span class="cc-row-dot" style="background:{color};"></span>{format_rupiah(nominal_values[nom])}</span>'
                f'<span class="cc-row-mid">{qty} keping ({pct}%)</span>'
                f'<span class="cc-row-right">{format_rupiah(subtotal)}</span>'
                '</div>'
                f'<div class="cc-bar-track"><div class="cc-bar-fill" style="width:{pct}%;background:{color};"></div></div>'
                '</div>'
            )

    return (
        '<div class="cc-result-card">'
        '<div class="cc-result-head">'
        '<h3 class="cc-result-title">Ringkasan Hasil</h3>'
        f'{head_pill}'
        '</div>'
        '<div class="cc-kpi-grid">'
        f'<div class="cc-kpi primary"><p class="cc-kpi-label">Total Nilai</p><p class="cc-kpi-value">{format_rupiah(total_value)}</p></div>'
        f'<div class="cc-kpi"><p class="cc-kpi-label">Total Koin</p><p class="cc-kpi-value">{total_coins}</p></div>'
        f'<div class="cc-kpi {kpi3_cls}"><p class="cc-kpi-label">{kpi3_label}</p><p class="cc-kpi-value">{kpi3_value}</p></div>'
        '</div>'
        f'{alerts_html}'
        '<p class="cc-breakdown-title">Rincian Pecahan</p>'
        f'{"".join(rows)}'
        '</div>'
    )


def render_editorial_features() -> str:
    return (
        '<div id="features" class="cc-section-head">'
        '<h2 class="cc-section-title">Hitung Lebih Cepat, Hasil Lebih Akurat</h2>'
        '<p class="cc-section-sub">Dirancang dengan alur Computer Vision modern agar proses menghitung uang koin terasa ringan, rapi, dan langsung siap dipakai.</p>'
        '</div>'
        '<div class="cc-feature-row">'
        '<div class="cc-feature-copy">'
        '<h3>Deteksi Koin Otomatis &amp; Instan</h3>'
        '<p>Seret &amp; lepas foto koin Rupiah Anda, dan sistem langsung memindai lokasi tiap keping dalam hitungan detik menggunakan model YOLO11n serta fallback deteksi tepi radial.</p>'
        '</div>'
        f'<div class="cc-feature-art">{ILLU_DETECT}</div>'
        '</div>'
        '<div class="cc-feature-row reverse">'
        '<div class="cc-feature-copy">'
        '<h3>Klasifikasi Nominal Presisi</h3>'
        '<p>Setiap potongan koin dikoreksi pencahayaannya dan diverifikasi dengan YOLO11s-cls plus TTA 4-arah agar nominal Rp100, Rp200, Rp500, dan Rp1.000 tetap tepat sekaligus menolak objek non-koin.</p>'
        '</div>'
        f'<div class="cc-feature-art">{ILLU_CLASSIFY}</div>'
        '</div>'
        '<div class="cc-feature-row">'
        '<div class="cc-feature-copy">'
        '<h3>Rincian Jelas &amp; Ekspor Praktis</h3>'
        '<p>Lihat foto berlabel lengkap dengan kode warna pecahan, jumlah keping, subtotal, dan total Rupiah. Hasil dapat langsung diunduh sebagai gambar PNG atau laporan CSV.</p>'
        '</div>'
        f'<div class="cc-feature-art">{ILLU_RESULTS}</div>'
        '</div>'
    )


def render_howto_card() -> str:
    steps = [
        "Seret &amp; lepas foto koin Rupiah ke area unggah di atas, atau aktifkan tab Kamera untuk memotret langsung.",
        "Tunggu beberapa detik saat AI menemukan lingkaran koin dan mengenali nominal tiap keping.",
        "Periksa gambar hasil deteksi, kode warna label, serta peringatan jika ada koin berkeyakinan rendah.",
        "Unduh gambar berlabel (PNG) atau rincian hitungan (CSV) saat hasil sudah sesuai.",
    ]
    steps_html = "".join(
        f'<div class="cc-step-item"><span class="cc-step-num">{i}</span><span>{txt}</span></div>'
        for i, txt in enumerate(steps, 1)
    )
    return (
        '<div id="how-it-works" class="cc-howto-card">'
        '<div class="cc-howto-left">'
        '<h3>Cara Menghitung Koin dengan CoinCount</h3>'
        f'<div class="cc-step-list">{steps_html}</div>'
        '</div>'
        f'<div class="cc-howto-right">{ILLU_APP_PREVIEW}</div>'
        '</div>'
    )


def render_capabilities_and_coins(assets: dict) -> str:
    caps = [
        (ICON_BOLT, "Proses Cepat Tanpa Instalasi", "Buka langsung di browser desktop maupun ponsel. Cukup unggah gambar dan total koin langsung keluar."),
        (ICON_DEVICE, "Nyaman di Semua Perangkat", "Tampilan responsif untuk layar laptop, tablet, dan smartphone agar mudah dipakai kapan saja."),
        (ICON_LAYERS, "4 Pecahan Koin Rupiah", "Mendukung koin Rp100, Rp200, Rp500 (kuningan & melati), serta Rp1.000 nikel dengan kode warna berbeda."),
        (ICON_SUN, "Koreksi Cahaya &amp; TTA 4-Arah", "Opsi peningkatan kontras dan rotasi pengujian membantu mengenali koin dalam kondisi pencahayaan beragam."),
        (ICON_CAMERA, "Unggah Foto &amp; Kamera Langsung", "Pilih gambar JPG, JPEG, PNG, atau WEBP dari galeri, atau jepret koin langsung lewat kamera."),
        (ICON_DOWNLOAD, "Ekspor Gambar &amp; CSV", "Simpan gambar berlabel bounding circle atau tabel rincian nominal dalam format CSV untuk pembukuan."),
    ]
    caps_html = "".join(
        '<div class="cc-cap-item">'
        f'<div class="cc-cap-head"><span class="cc-cap-icon">{icon}</span><h4>{title}</h4></div>'
        f'<p>{desc}</p>'
        '</div>'
        for icon, title, desc in caps
    )

    coins = [
        ("coin_100", "Rp100", "Aluminium perak", DOT_COLORS["100"], "Biru"),
        ("coin_200", "Rp200", "Aluminium ringan", DOT_COLORS["200"], "Hijau"),
        ("coin_500", "Rp500", "Kuningan & Melati", DOT_COLORS["500"], "Kuning"),
        ("coin_1000", "Rp1.000", "Baja lapis nikel", DOT_COLORS["1000"], "Merah"),
    ]
    coins_html = "".join(
        '<div class="cc-coin-card">'
        f'<div class="cc-coin-img-wrap">{f"<img src=\"{assets[k]}\" alt=\"Koin {name}\"/>" if assets.get(k) else ""}</div>'
        '<div class="cc-coin-meta">'
        f'<div><h4 class="cc-coin-name">{name}</h4><p class="cc-coin-desc">{desc}</p></div>'
        f'<span class="cc-coin-tag"><span class="cc-row-dot" style="background:{color};"></span>{lbl}</span>'
        '</div>'
        '</div>'
        for k, name, desc, color, lbl in coins
    )

    return (
        '<div id="supported-coins" class="cc-section-head">'
        '<h2 class="cc-section-title">Semua yang Kamu Butuhkan di Satu Halaman</h2>'
        '<p class="cc-section-sub">Fitur ringkas dan dukungan pecahan lengkap untuk mempermudah perhitungan koin sehari-hari.</p>'
        '</div>'
        f'<div class="cc-capabilities-grid">{caps_html}</div>'
        f'<div class="cc-coins-strip">{coins_html}</div>'
    )


def render_faq() -> str:
    faqs = [
        (
            "Pecahan koin apa saja yang didukung oleh CoinCount?",
            "Saat ini CoinCount mengenali 4 pecahan koin Rupiah yang paling umum beredar: Rp100, Rp200, Rp500 (seri kuningan maupun melati), dan Rp1.000. Setiap pecahan diberi kode warna berbeda pada hasil deteksi.",
            True,
        ),
        (
            "Bagaimana cara mengambil foto agar hasil deteksi paling akurat?",
            "Foto koin lurus dari atas (sudut 90°), usahakan tiap keping tidak saling bertumpuk, gunakan latar polos yang kontras, dan pastikan pencahayaan cukup merata tanpa pantulan lampu tajam.",
            False,
        ),
        (
            "Mengapa ada koin yang terlewat atau objek bukan koin ikut terhitung?",
            "Jika ada koin yang terlewat, buka Pengaturan Deteksi di bawah area unggah lalu pilih mode Lebih sensitif. Sebaliknya, jika ada objek palsu yang ikut terhitung, gunakan mode Lebih ketat.",
            False,
        ),
        (
            "Apa arti warna peringatan merah, kuning, biru, dan hijau?",
            "Hijau menandakan aksi utama atau status siap/akurasi tinggi. Kuning memperingatkan koin berkeyakinan rendah atau hasil kosong. Merah digunakan khusus untuk aksi hapus/reset dan kondisi error. Biru menandakan informasi atau tombol unduh hasil.",
            False,
        ),
        (
            "Apakah CoinCount bisa digunakan lewat HP?",
            "Ya. Halaman ini responsif untuk layar ponsel dan dilengkapi mode Kamera agar Anda dapat memotret koin langsung tanpa harus memindahkan file ke komputer.",
            False,
        ),
    ]
    items_html = "".join(
        f'<details class="cc-faq-item"{" open" if is_open else ""}>'
        f'<summary><span>{q}</span><span class="cc-faq-chev">{ICON_CHEVRON_DOWN}</span></summary>'
        f'<p class="cc-faq-body">{a}</p>'
        '</details>'
        for q, a, is_open in faqs
    )
    return (
        '<div id="faq" class="cc-section-head">'
        '<h2 class="cc-section-title">Pertanyaan Umum (FAQ)</h2>'
        '</div>'
        f'<div class="cc-faq-wrap">{items_html}</div>'
    )


def render_footer(models_ready: bool = True, wordmark_uri: str = "") -> str:
    status_pill = (
        '<span class="cc-pill success">Model Siap Digunakan</span>'
        if models_ready
        else '<span class="cc-pill danger">Model Tidak Ditemukan</span>'
    )
    brand_html = (
        f'<img class="cc-brand-wordmark" src="{wordmark_uri}" alt="CoinCount"/>'
        if wordmark_uri
        else '<span>CoinCount</span>'
    )
    arrow_up = (
        '<svg width="14" height="14" viewBox="0 0 24 24" fill="none" '
        'stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round">'
        '<line x1="12" y1="19" x2="12" y2="5"/><polyline points="5 12 12 5 19 12"/></svg>'
    )
    return (
        '<div class="cc-footer-wrap">'
        '<footer class="cc-footer">'
        '<div class="cc-footer-grid">'
        '<div class="cc-footer-brand">'
        f'<a class="cc-brand" href="#upload">{brand_html}</a>'
        '<p>Aplikasi pendeteksi dan penghitung koin Rupiah otomatis berbasis Computer Vision 2-tahap. Cepat, akurat, dan siap dipakai langsung di browser.</p>'
        f'{status_pill}'
        '</div>'
        '<div class="cc-footer-col">'
        '<h4>Navigasi</h4>'
        '<ul>'
        '<li><a href="#upload">Hitung Koin</a></li>'
        '<li><a href="#features">Fitur Unggulan</a></li>'
        '<li><a href="#how-it-works">Cara Kerja</a></li>'
        '<li><a href="#supported-coins">Jenis Koin</a></li>'
        '<li><a href="#faq">FAQ</a></li>'
        '</ul>'
        '</div>'
        '<div class="cc-footer-col">'
        '<h4>Pecahan Didukung</h4>'
        '<ul>'
        f'<li><span class="cc-row-dot" style="background:{DOT_COLORS["100"]};"></span>Rp100 · Biru</li>'
        f'<li><span class="cc-row-dot" style="background:{DOT_COLORS["200"]};"></span>Rp200 · Hijau</li>'
        f'<li><span class="cc-row-dot" style="background:{DOT_COLORS["500"]};"></span>Rp500 · Kuning</li>'
        f'<li><span class="cc-row-dot" style="background:{DOT_COLORS["1000"]};"></span>Rp1.000 · Merah</li>'
        '</ul>'
        '</div>'
        '<div class="cc-footer-col">'
        '<h4>Teknologi</h4>'
        '<ul>'
        '<li>YOLO11n Detector</li>'
        '<li>YOLO11s-cls Classifier</li>'
        '<li>Koreksi Cahaya &amp; TTA 4-Arah</li>'
        '<li>Ekspor PNG &amp; CSV</li>'
        '</ul>'
        '</div>'
        '</div>'
        '<div class="cc-footer-bottom">'
        '<span>© 2026 CoinCount. Seluruh hak cipta dilindungi.</span>'
        f'<a class="cc-back-top" href="#upload"><span>Kembali ke atas</span>{arrow_up}</a>'
        '</div>'
        '</footer>'
        '</div>'
    )


SCROLLSPY_HTML = """
<script>
(function () {
  const doc = window.parent.document;
  const labels = {
    upload: "Hitung",
    features: "Fitur",
    "how-it-works": "Cara Kerja",
    "supported-coins": "Jenis Koin",
    faq: "FAQ"
  };
  const sectionIds = Object.keys(labels);

  function getScroller() {
    const candidates = [
      doc.querySelector('[data-testid="stMain"]'),
      doc.querySelector('[data-testid="stAppViewContainer"]'),
      doc.querySelector('section.main'),
      doc.scrollingElement,
      doc.documentElement
    ];
    for (const el of candidates) {
      if (el && el.scrollHeight > el.clientHeight + 20) return el;
    }
    return window.parent;
  }

  function update() {
    const navbar = doc.getElementById("cc-navbar");
    const bar = doc.getElementById("cc-scroll-bar");
    const activeLabel = doc.getElementById("cc-active-label");
    if (!navbar) return;

    const scroller = getScroller();
    const isWin = scroller === window.parent;
    const scrollTop = isWin ? window.parent.scrollY : scroller.scrollTop;
    const maxScroll = isWin
      ? Math.max(1, doc.documentElement.scrollHeight - window.parent.innerHeight)
      : Math.max(1, scroller.scrollHeight - scroller.clientHeight);

    navbar.classList.toggle("scrolled", scrollTop > 12);
    if (bar) {
      const pct = Math.min(100, Math.max(0, (scrollTop / maxScroll) * 100));
      bar.style.width = pct.toFixed(1) + "%";
    }

    const marker = 150;
    let activeId = sectionIds[0];
    if (scrollTop + 40 >= maxScroll) {
      activeId = sectionIds[sectionIds.length - 1];
    } else {
      for (const id of sectionIds) {
        const sec = doc.getElementById(id);
        if (!sec) continue;
        const rect = sec.getBoundingClientRect();
        if (rect.top <= marker) {
          activeId = id;
        }
      }
    }

    navbar.querySelectorAll(".cc-nav-links a[data-section]").forEach((link) => {
      link.classList.toggle("active", link.getAttribute("data-section") === activeId);
    });
    if (activeLabel && labels[activeId]) {
      activeLabel.textContent = labels[activeId];
    }
  }

  function bindLinks() {
    doc.querySelectorAll('.cc-nav a[href^="#"], .cc-footer a[href^="#"]').forEach((link) => {
      if (link.dataset.ccBound) return;
      link.dataset.ccBound = "1";
      link.addEventListener("click", (e) => {
        const href = link.getAttribute("href");
        if (!href || href.length < 2) return;
        const target = doc.getElementById(href.slice(1));
        if (!target) return;
        e.preventDefault();
        const scroller = getScroller();
        const offset = 92;
        if (scroller === window.parent) {
          const top = target.getBoundingClientRect().top + window.parent.scrollY - offset;
          window.parent.scrollTo({ top: Math.max(0, top), behavior: "smooth" });
        } else {
          const scrollerTop = scroller.getBoundingClientRect().top;
          const top = scroller.scrollTop + (target.getBoundingClientRect().top - scrollerTop) - offset;
          scroller.scrollTo({ top: Math.max(0, top), behavior: "smooth" });
        }
      });
    });
  }

  if (window.parent.__ccScrollCleanup) {
    window.parent.__ccScrollCleanup();
  }

  const scroller = getScroller();
  const onScroll = () => requestAnimationFrame(update);
  window.parent.addEventListener("scroll", onScroll, { passive: true });
  window.parent.addEventListener("resize", onScroll, { passive: true });
  if (scroller !== window.parent) {
    scroller.addEventListener("scroll", onScroll, { passive: true });
  }
  const stMain = doc.querySelector('[data-testid="stMain"]');
  if (stMain && stMain !== scroller) {
    stMain.addEventListener("scroll", onScroll, { passive: true });
  }

  window.parent.__ccScrollCleanup = () => {
    window.parent.removeEventListener("scroll", onScroll);
    window.parent.removeEventListener("resize", onScroll);
    if (scroller !== window.parent) scroller.removeEventListener("scroll", onScroll);
    if (stMain && stMain !== scroller) stMain.removeEventListener("scroll", onScroll);
  };

  bindLinks();
  update();
  setTimeout(() => { bindLinks(); update(); }, 250);
  setTimeout(() => { bindLinks(); update(); }, 800);
})();
</script>
"""
