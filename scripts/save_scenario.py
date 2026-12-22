#!/usr/bin/env python3
"""
Overwrite-proof experiment archiver for I-131 Isolation Room Geant4 simulations.

Saves a completed run from build/output/ into:
  results/<scenario_id>/
    ├── README.md                    # Human-readable Vietnamese/English scenario summary & key results
    ├── METADATA.json                # Machine-readable parameters, inputs & summary metrics
    ├── all_configs_summary.csv      # 28-config summary (Edep + TLE)
    ├── final_48h_dose_report.txt    # Full 48h report
    ├── final_48h_dose_report.csv    # Full 48h CSV
    ├── kgamma_validation.txt / .csv # K-gamma benchmark verification
    ├── organs/                      # All 28 per-organ CSV files (config_*.csv)
    └── inputs/                      # Snapshot of macro & schedule_48h.json used

Automatically appends to:
  results/experiments_registry.csv
  results/EXPERIMENTS_INDEX.md

NEVER overwrites an existing scenario folder.
"""

import argparse
import csv
import datetime
import json
import os
import pathlib
import shutil
import sys


def parse_args():
    p = argparse.ArgumentParser(description="Archive a Geant4 simulation run safely without overwriting.")
    p.add_argument("--id", required=True, help="Unique scenario ID, e.g. S01_baseline_concrete200_male2mm_110M")
    p.add_argument("--category", default="baseline", help="Category tag (baseline, shielding, geometry, biokinetics, schedule, phantom, source)")
    p.add_argument("--note", required=True, help="Clear description of what makes this scenario distinct")
    p.add_argument("--source-dir", default="build/output", help="Directory containing Geant4 outputs (default: build/output)")
    p.add_argument("--macro", default="macros/run_all_configs.mac", help="Macro file used for this run")
    p.add_argument("--schedule", default="data/schedule_48h.json", help="48h schedule JSON used for this run")
    p.add_argument("--room-desc", default="Main 4770x4170 mm (A=2485 > B=2285), WC 1475x1500 mm (wall centerlines), H=3000 mm")
    p.add_argument("--shielding-desc", default="All walls/partition/floor/ceiling: 200 mm G4_CONCRETE (rho=2.30 g/cm3); Main door 3 mm Pb; WC door 40 mm wood")
    p.add_argument("--phantom-desc", default="Male BuiltinVoxel 2x2x5 mm^3 (Skin ~2 mm: 3.56 kg stand / 4.08 kg sit; Total: 71.88 / 70.92 kg)")
    p.add_argument("--source-desc", default="Full 23-line I-131 ICRP 107 (Y=1.05749); Organ weights: 15% thyroid, 15% bladder, 5% stomach, 5% salivary, 60% whole-body")
    p.add_argument("--primary-model", default="THW_LeePark_16h", help="Primary decay/biokinetic model ID from final_48h_dose_report.csv")
    return p.parse_args()


def read_csv_rows(path: pathlib.Path):
    if not path.exists():
        return []
    with open(path, "r", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def main():
    args = parse_args()
    project_root = pathlib.Path(__file__).resolve().parent.parent
    src_dir = (project_root / args.source_dir).resolve()
    results_root = project_root / "results"
    dest_dir = results_root / args.id

    if not src_dir.exists():
        print(f"[ERROR] Source output directory does not exist: {src_dir}")
        sys.exit(1)

    if dest_dir.exists():
        print(f"[ERROR] Scenario directory ALREADY EXISTS (overwrite blocked for safety): {dest_dir}")
        print("        Please choose a new unique --id (e.g. S02_..., S03_...).")
        sys.exit(2)

    required_files = ["all_configs_summary.csv", "final_48h_dose_report.txt", "final_48h_dose_report.csv"]
    missing = [f for f in required_files if not (src_dir / f).exists()]
    if missing:
        print(f"[ERROR] Missing required output files in {src_dir}: {missing}")
        sys.exit(1)

    # Create structured destination folders
    organs_dir = dest_dir / "organs"
    inputs_dir = dest_dir / "inputs"
    organs_dir.mkdir(parents=True, exist_ok=False)
    inputs_dir.mkdir(parents=True, exist_ok=False)

    # Copy top-level output files & per-organ CSVs
    top_files = [
        "all_configs_summary.csv",
        "final_48h_dose_report.txt",
        "final_48h_dose_report.csv",
        "kgamma_validation.txt",
        "kgamma_validation.csv",
    ]
    for fname in top_files:
        fpath = src_dir / fname
        if fpath.exists():
            shutil.copy2(fpath, dest_dir / fname)

    organ_count = 0
    for fpath in sorted(src_dir.glob("config_*.csv")):
        shutil.copy2(fpath, organs_dir / fpath.name)
        organ_count += 1

    # Snapshot input files
    macro_path = (project_root / args.macro).resolve()
    if macro_path.exists():
        shutil.copy2(macro_path, inputs_dir / macro_path.name)
    sched_path = (project_root / args.schedule).resolve()
    if sched_path.exists():
        shutil.copy2(sched_path, inputs_dir / sched_path.name)

    # Extract summary statistics from CSVs
    cfg_rows = read_csv_rows(dest_dir / "all_configs_summary.csv")
    dose_rows = read_csv_rows(dest_dir / "final_48h_dose_report.csv")
    kg_rows = read_csv_rows(dest_dir / "kgamma_validation.csv")
    kg = kg_rows[-1] if kg_rows else {}

    total_room_photons = sum(int(float(r["n_photons"])) for r in cfg_rows)
    kg_photons = int(float(kg["n_photons"])) if kg and "n_photons" in kg else 0
    total_photons = total_room_photons + kg_photons

    # Extract primary model results
    prim_ab = next((r for r in dose_rows if r["biokinetic_model"] == args.primary_model and "A -> B" in r["direction"]), {})
    prim_ba = next((r for r in dose_rows if r["biokinetic_model"] == args.primary_model and "B -> A" in r["direction"]), {})

    timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    metadata = {
        "scenario_id": args.id,
        "category": args.category,
        "archived_at": timestamp,
        "note": args.note,
        "parameters": {
            "room_geometry": args.room_desc,
            "shielding": args.shielding_desc,
            "phantom": args.phantom_desc,
            "source": args.source_desc,
            "macro_file": args.macro,
            "schedule_file": args.schedule,
            "n_configs": len(cfg_rows),
            "n_organ_csvs": organ_count,
            "total_room_photons": total_room_photons,
            "kgamma_photons": kg_photons,
            "total_photons": total_photons,
        },
        "kgamma_validation": {
            "verdict": kg.get("verdict", "N/A"),
            "gamma_delta_sim": kg.get("gamma_delta_sim", "N/A"),
            "diff_ref_pct": kg.get("diff_ref_pct", "N/A"),
            "gamma_hstar10_sim": kg.get("gamma_hstar10_sim", "N/A"),
            "gamma_tissue_cpe_sim": kg.get("gamma_tissue_cpe_sim", "N/A"),
        },
        "primary_48h_results_OptionB": {
            "model_id": args.primary_model,
            "A_to_B_edep_uSv": prim_ab.get("optionB_edep_uSv", "N/A"),
            "A_to_B_edep_err_uSv": prim_ab.get("optionB_edep_err_uSv", "N/A"),
            "A_to_B_tle_uSv": prim_ab.get("optionB_tle_uSv", "N/A"),
            "A_to_B_tle_err_uSv": prim_ab.get("optionB_tle_err_uSv", "N/A"),
            "B_to_A_edep_uSv": prim_ba.get("optionB_edep_uSv", "N/A"),
            "B_to_A_edep_err_uSv": prim_ba.get("optionB_edep_err_uSv", "N/A"),
            "B_to_A_tle_uSv": prim_ba.get("optionB_tle_uSv", "N/A"),
            "B_to_A_tle_err_uSv": prim_ba.get("optionB_tle_err_uSv", "N/A"),
        },
    }

    with open(dest_dir / "METADATA.json", "w", encoding="utf-8") as f:
        json.dump(metadata, f, indent=2, ensure_ascii=False)

    # Write human-readable README.md inside scenario folder
    readme_lines = [
        f"# Kịch bản: `{args.id}`",
        "",
        f"- **Phân loại (Category)**: `{args.category}`",
        f"- **Thời điểm lưu**: `{timestamp}`",
        f"- **Mô tả / Ghi chú**: {args.note}",
        "",
        "## 1. Thông số cấu hình đã sử dụng",
        f"- **Hình học phòng**: {args.room_desc}",
        f"- **Che chắn & Vật liệu**: {args.shielding_desc}",
        f"- **Hình nộm Voxel**: {args.phantom_desc}",
        f"- **Nguồn bức xạ $^{{131}}\\text{{I}}$**: {args.source_desc}",
        f"- **Tổng số hạt mô phỏng**: `{total_photons:,}` photon (`{total_room_photons:,}` phòng + `{kg_photons:,}` kiểm chuẩn $K_\\gamma$ trên `{len(cfg_rows)}` cấu hình)",
        f"- **Tệp đầu vào đã sao lưu**: `inputs/{macro_path.name}` và `inputs/{sched_path.name}`",
        "",
        f"## 2. Kết quả chính (Mô hình `{args.primary_model}`, Phương án B thời gian thực)",
        "",
        "| Chiều chiếu | Analog Edep ($\\mu$Sv) | TLE Kerma ($\\mu$Sv) | Kiểm chuẩn $K_\\gamma$ |",
        "| :---: | :---: | :---: | :---: |",
        f"| **$A \\to B$** | `{prim_ab.get('optionB_edep_uSv','N/A')} ± {prim_ab.get('optionB_edep_err_uSv','N/A')}` | `{prim_ab.get('optionB_tle_uSv','N/A')} ± {prim_ab.get('optionB_tle_err_uSv','N/A')}` | `{kg.get('verdict','N/A')}` (`{kg.get('gamma_delta_sim','N/A')}`) |",
        f"| **$B \\to A$** | `{prim_ba.get('optionB_edep_uSv','N/A')} ± {prim_ba.get('optionB_edep_err_uSv','N/A')}` | `{prim_ba.get('optionB_tle_uSv','N/A')} ± {prim_ba.get('optionB_tle_err_uSv','N/A')}` | Sai lệch `{kg.get('diff_ref_pct','N/A')}%` |",
        "",
        "## 3. Cấu trúc file trong thư mục này",
        "- `all_configs_summary.csv`: Bảng suất liều 28 cấu hình (Analog Edep + TLE Kerma).",
        "- `final_48h_dose_report.txt` & `.csv`: Báo cáo tích phân liều 48 giờ theo 4 mô hình động học sinh học.",
        "- `kgamma_validation.txt` & `.csv`: Kết quả kiểm chuẩn hằng số gamma $K_\\gamma$.",
        f"- `organs/`: Chứa đầy đủ `{organ_count}` file chi tiết liều từng cơ quan ICRP 103 (`config_*.csv`).",
        "- `inputs/`: Bản sao bất biến của macro Geant4 và lịch sinh hoạt `schedule_48h.json` tại thời điểm chạy.",
        "- `METADATA.json`: Siêu dữ liệu máy đọc được phục vụ so sánh tự động giữa các kịch bản.",
    ]
    with open(dest_dir / "README.md", "w", encoding="utf-8") as f:
        f.write("\n".join(readme_lines) + "\n")

    # Update master CSV registry
    reg_csv = results_root / "experiments_registry.csv"
    reg_fields = [
        "scenario_id", "category", "primary_model", "archived_at", "total_photons", "kgamma_verdict",
        "A2B_edep_uSv", "A2B_edep_err", "A2B_tle_uSv", "A2B_tle_err",
        "B2A_edep_uSv", "B2A_edep_err", "B2A_tle_uSv", "B2A_tle_err",
        "note"
    ]
    existing_rows = read_csv_rows(reg_csv)
    for r in existing_rows:
        if "primary_model" not in r or not r["primary_model"]:
            r["primary_model"] = "THW_LeePark_16h"
    new_row = {
        "scenario_id": args.id,
        "category": args.category,
        "primary_model": args.primary_model,
        "archived_at": timestamp,
        "total_photons": str(total_photons),
        "kgamma_verdict": kg.get("verdict", "N/A"),
        "A2B_edep_uSv": prim_ab.get("optionB_edep_uSv", "N/A"),
        "A2B_edep_err": prim_ab.get("optionB_edep_err_uSv", "N/A"),
        "A2B_tle_uSv": prim_ab.get("optionB_tle_uSv", "N/A"),
        "A2B_tle_err": prim_ab.get("optionB_tle_err_uSv", "N/A"),
        "B2A_edep_uSv": prim_ba.get("optionB_edep_uSv", "N/A"),
        "B2A_edep_err": prim_ba.get("optionB_edep_err_uSv", "N/A"),
        "B2A_tle_uSv": prim_ba.get("optionB_tle_uSv", "N/A"),
        "B2A_tle_err": prim_ba.get("optionB_tle_err_uSv", "N/A"),
        "note": args.note,
    }
    existing_rows.append(new_row)
    with open(reg_csv, "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=reg_fields)
        writer.writeheader()
        writer.writerows(existing_rows)

    # Rebuild master Markdown index (EXPERIMENTS_INDEX.md)
    idx_lines = [
        "# Danh Mục Lưu Trữ & So Sánh Các Kịch Bản Mô Phỏng Geant4 ($^{131}\\text{I}$)",
        "",
        "> Mỗi kịch bản được lưu trong một thư mục độc lập dưới `results/<scenario_id>/`, kèm bản sao `inputs/` và `METADATA.json`. Công cụ `scripts/save_scenario.py` **tuyệt đối không ghi đè** kịch bản cũ.",
        "",
        "| Mã kịch bản (`scenario_id`) | Phân loại | Mô hình suy giảm | Tổng photon | $K_\\gamma$ | $A \\to B$ Edep ($\\mu$Sv) | $A \\to B$ TLE ($\\mu$Sv) | $B \\to A$ Edep ($\\mu$Sv) | $B \\to A$ TLE ($\\mu$Sv) | Ghi chú kịch bản |",
        "| :--- | :---: | :---: | ---: | :---: | :---: | :---: | :---: | :---: | :--- |",
    ]
    for r in existing_rows:
        sid = r["scenario_id"]
        idx_lines.append(
            f"| [`{sid}`](./{sid}/README.md) | `{r['category']}` | `{r['primary_model']}` | {int(r['total_photons']):,} | {r['kgamma_verdict']} | "
            f"{r['A2B_edep_uSv']} ± {r['A2B_edep_err']} | {r['A2B_tle_uSv']} ± {r['A2B_tle_err']} | "
            f"{r['B2A_edep_uSv']} ± {r['B2A_edep_err']} | {r['B2A_tle_uSv']} ± {r['B2A_tle_err']} | {r['note']} |"
        )
    idx_lines.extend([
        "",
        "## Quy ước đặt tên kịch bản tiếp theo",
        "- `S01_baseline_...`: Kịch bản chuẩn đối chiếu gốc (bê tông 200 mm, phòng 4770×4170, WC 1475×1500, hình nộm nam 2×2×5 mm).",
        "- `S02_shielding_...`: Thay đổi vật liệu / độ dày vách ngăn (ví dụ vách lõi chì Pb, bê tông 250/350 mm, vách có khe trần...).",
        "- `S03_schedule_...`: Thay đổi lịch sinh hoạt / thời điểm uống thuốc (ví dụ uống buổi chiều, tách giờ sofa, tăng/giảm đi lại).",
        "- `S04_source_...`: Thay đổi phân bố trọng số cơ quan nguồn hoặc phổ phát xạ.",
        "- `S05_phantom_...`: Thay đổi giới tính / cấu hình hình nộm (nữ, ICRP 110 AM/AF...).",
    ])
    with open(results_root / "EXPERIMENTS_INDEX.md", "w", encoding="utf-8") as f:
        f.write("\n".join(idx_lines) + "\n")

    print(f"[OK] Archived scenario cleanly -> {dest_dir}")
    print(f"     Saved {organ_count} per-organ CSVs in {organs_dir}")
    print(f"     Updated {reg_csv} and {results_root / 'EXPERIMENTS_INDEX.md'}")


if __name__ == "__main__":
    main()
