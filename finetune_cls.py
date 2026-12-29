import argparse
import os
import shutil
from pathlib import Path

from ultralytics import YOLO

CLASSES = ["100", "200", "500", "1000", "bukan_koin"]


def validate_dataset_dir(data_dir: Path):
    counts = {}
    for split in ("train", "val"):
        split_dir = data_dir / split
        if not split_dir.is_dir():
            raise SystemExit(f"Folder tidak ditemukan: {split_dir}")
        counts[split] = {}
        for cls_name in CLASSES:
            cls_dir = split_dir / cls_name
            if not cls_dir.is_dir():
                raise SystemExit(f"Folder kelas tidak ditemukan: {cls_dir}")
            n = sum(
                1
                for p in cls_dir.iterdir()
                if p.is_file() and p.suffix.lower() in {".jpg", ".jpeg", ".png", ".webp", ".bmp"}
            )
            counts[split][cls_name] = n
    print("Distribusi dataset:")
    for split in ("train", "val"):
        row = " | ".join(f"{c}: {counts[split][c]}" for c in CLASSES)
        print(f"  {split:5s}: {row}")
    for cls_name in CLASSES:
        if counts["train"][cls_name] == 0 or counts["val"][cls_name] == 0:
            raise SystemExit(f"Kelas '{cls_name}' kosong di train atau val.")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--data", required=True, help="Folder dataset berisi train/ dan val/ dengan 5 subfolder kelas")
    parser.add_argument("--base-model", default="best_cls.pt")
    parser.add_argument("--epochs", type=int, default=20)
    parser.add_argument("--batch", type=int, default=32)
    parser.add_argument("--imgsz", type=int, default=224)
    parser.add_argument("--lr0", type=float, default=3e-4)
    parser.add_argument("--device", default="0")
    parser.add_argument("--project", default="runs_cls_ft")
    parser.add_argument("--name", default="coincount_cls_ft")
    parser.add_argument("--out", default="best_cls_ft.pt")
    parser.add_argument("--workers", type=int, default=2)
    parser.add_argument("--patience", type=int, default=8)
    args = parser.parse_args()

    data_dir = Path(args.data)
    validate_dataset_dir(data_dir)

    if not os.path.exists(args.base_model):
        raise SystemExit(f"Model dasar tidak ditemukan: {args.base_model}")

    model = YOLO(args.base_model)
    results = model.train(
        data=str(data_dir),
        epochs=args.epochs,
        imgsz=args.imgsz,
        batch=args.batch,
        device=args.device,
        optimizer="AdamW",
        lr0=args.lr0,
        lrf=0.05,
        weight_decay=0.0005,
        warmup_epochs=2.0,
        patience=args.patience,
        workers=args.workers,
        degrees=180.0,
        fliplr=0.5,
        flipud=0.5,
        scale=0.15,
        translate=0.05,
        hsv_h=0.015,
        hsv_s=0.4,
        hsv_v=0.4,
        erasing=0.1,
        auto_augment="randaugment",
        project=args.project,
        name=args.name,
        exist_ok=True,
    )

    best_pt = Path(results.save_dir) / "weights" / "best.pt"
    if best_pt.exists():
        shutil.copy2(best_pt, args.out)
        print(f"Model terbaik disalin ke: {args.out}")
    else:
        print(f"Selesai, cek bobot di: {results.save_dir}")

    val_res = YOLO(str(best_pt if best_pt.exists() else args.base_model)).val(
        data=str(data_dir),
        imgsz=args.imgsz,
        batch=args.batch,
        device=args.device,
    )
    print(f"Val top1: {val_res.top1:.4f} | top5: {val_res.top5:.4f}")


if __name__ == "__main__":
    main()
