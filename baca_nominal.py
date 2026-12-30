"""Baca nominal koin: OCR angka di koin, kalau gagal pakai model klasifikasi."""
import re
from collections import defaultdict

import numpy as np
from PIL import Image
from rapidocr_onnxruntime import RapidOCR

_ocr = RapidOCR()


def baca_nominal(crop, model_cls):
    """crop: gambar PIL satu koin. Hasil: (nominal, sumber).
    nominal None berarti bukan koin; sumber 'cls' sebaiknya dicek pengguna."""
    crop = crop.convert("RGB").resize((320, 320), Image.BICUBIC)
    skor = defaultdict(float)
    for sudut in range(0, 360, 30):  # koin bisa menghadap ke arah mana saja
        putar = crop.rotate(sudut, Image.BICUBIC, fillcolor=(128, 128, 128))
        hasil, _ = _ocr(np.array(putar)[:, :, ::-1], use_cls=False)
        for _, teks, yakin in hasil or []:
            if re.fullmatch(r"1000|500|200|100", teks.strip()):
                skor[int(teks.strip())] += float(yakin)
    if skor:
        return max(skor, key=skor.get), "ocr"
    r = model_cls.predict(crop, verbose=False)[0]
    nama = r.names[r.probs.top1]
    return (int(nama) if nama.isdigit() else None), "cls"
