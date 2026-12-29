import streamlit as st
from PIL import Image, ImageOps
from ultralytics import YOLO

st.set_page_config(page_title="CoinCount", page_icon="🪙")


@st.cache_resource
def load_model():
    return YOLO("best.pt")


st.title("CoinCount")
st.write("Hitung jumlah dan total nilai koin rupiah dari foto.")

sumber = st.radio("Sumber gambar", ["Kamera", "Unggah foto"], horizontal=True)
conf = st.slider("Ambang keyakinan (confidence)", 0.1, 0.9, 0.5, 0.05)

if sumber == "Kamera":
    file = st.camera_input("Arahkan kamera ke koin, lalu jepret")
else:
    file = st.file_uploader("Pilih foto", type=["jpg", "jpeg", "png"])

if file:
    gambar = ImageOps.exif_transpose(Image.open(file)).convert("RGB")
    hasil = load_model().predict(gambar, conf=conf, agnostic_nms=True)[0]

    # nama kelas seperti coin_500_e2016 -> 500
    nilai = [int(hasil.names[int(c)].split("_")[1]) for c in hasil.boxes.cls]

    st.image(hasil.plot(), channels="BGR")

    kiri, kanan = st.columns(2)
    kiri.metric("Jumlah koin", len(nilai))
    kanan.metric("Total nilai", f"Rp{sum(nilai):,}".replace(",", "."))

    if nilai:
        st.table(
            [
                {"Nominal": f"Rp{n}", "Keping": nilai.count(n), "Subtotal": f"Rp{n * nilai.count(n)}"}
                for n in sorted(set(nilai))
            ]
        )
    else:
        st.info("Belum ada koin terdeteksi. Coba turunkan ambang keyakinan.")
