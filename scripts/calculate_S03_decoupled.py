#!/usr/bin/env python3
"""
Post-processing calculator & archiver for Scenario S03:
Decoupled Verification Model (Fixed Thyroid Ellipsoid Source -> Moving Spherical Air Detector).

Computes 48-hour doses for:
  - Constant Activity (A(t) = A0 = 5550 MBq, 48.000 h)
  - Physical Decay Only (T_1/2 = 8.0228 d = 192.5472 h, 44.082 h)
  - Effective Decay (T_eff = 16.0 h [Lee & Park 2010], 20.198 h; T_eff = 16.5 h [Al Aamri 2019], 20.635 h)
Across 3 detector quantities: H*(10) [uSv], E_ISO [uSv], and Air Kerma K_air [uGy].
"""

import csv
import datetime
import json
import math
import os
import pathlib
import shutil
import sys

LN2 = math.log(2.0)
A0_BQ = 5.55e9


def int_exp_h(t1, t2, thalf_h):
    lam = LN2 / thalf_h
    return (math.exp(-lam * t1) - math.exp(-lam * t2)) / lam


DECAY_MODELS = [
    ("ConstA0_48h",       "Hang so (Khong suy giam, A(t) = A0 = 5550 MBq)",            lambda t1, t2: t2 - t1),
    ("PhysDecay_8.0228d", "Suy giam vat ly thuan tuy (T_1/2 = 8.0228 ngay = 192.55 h)", lambda t1, t2: int_exp_h(t1, t2, 8.0228 * 24.0)),
    ("Teff_16.0h",        "Suy giam hieu dung (T_eff = 16.0 h, Lee & Park 2010)",       lambda t1, t2: int_exp_h(t1, t2, 16.0)),
    ("Teff_16.5h",        "Suy giam hieu dung bao thu (T_eff = 16.5 h, Al Aamri 2019)", lambda t1, t2: int_exp_h(t1, t2, 16.5)),
]


def load_decoupled_csv(path: pathlib.Path):
    data = {}
    with open(path, "r", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            key = (r["config_name"], r["detector_name"])
            data[key] = {
                "hits": int(float(r["det_hits"])),
                "n_photons": int(float(r["n_photons"])),
                "kair": float(r["kair_Gy_per_decay"]),
                "kair_re": float(r["kair_rel_err_pct"]) / 100.0,
                "kair_rate": float(r["kair_rate_uGy_h"]),
                "h10": float(r["hstar10_Sv_per_decay"]),
                "h10_re": float(r["hstar10_rel_err_pct"]) / 100.0,
                "h10_rate": float(r["hstar10_rate_uSv_h"]),
                "eiso": float(r["eiso_Sv_per_decay"]),
                "eiso_re": float(r["eiso_rel_err_pct"]) / 100.0,
                "eiso_rate": float(r["eiso_rate_uSv_h"]),
            }
    return data


def load_individual_hours_from_schedule(sched_path: pathlib.Path):
    """Extract exact individual 48h time spent by Patient A and Patient B from schedule_48h.json."""
    with open(sched_path, "r", encoding="utf-8") as f:
        slots = json.load(f)["slots"]

    # Map state "posA_posB" to each patient's detector station
    map_a = {
        "Bed": "Bed_Target", "Sofa": "Sofa_Target", "WC": "WC",
        "Sink": "Sink", "CorridorA": "CorridorA", "CorridorB": "CorridorB",
    }
    hrs_A = {v: 0.0 for v in map_a.values()}
    hrs_B = {v: 0.0 for v in map_a.values()}

    for s in slots:
        dt = s["t_end"] - s["t_start"]
        pA, pB = s["state"].split("_")
        hrs_A[map_a[pA]] += dt
        hrs_B[map_a[pB]] += dt
    return hrs_A, hrs_B


def eval_variant(data, src_weights, target_hours, decay_fn, qty="h10"):
    """
    Evaluate stationary-weighted decoupled 48h dose:
      D = A0 * int_0^48(A(t)/A0) * sum_{src} w_src * sum_{det} (t_det / 48) * d(src, det)
    Returns (dose_uSv, err_uSv, breakdown_by_det).
    """
    total_h = sum(target_hours.values())
    cum_A_Bqs = A0_BQ * decay_fn(0.0, 48.0) * 3600.0
    re_key = qty + "_re"

    total_uSv = 0.0
    var_uSv2 = 0.0
    by_det = {}

    for det_name, hrs in target_hours.items():
        if hrs <= 0.0:
            continue
        f_det = hrs / total_h
        det_val = 0.0
        det_var = 0.0
        for cfg_name, w_src in src_weights.items():
            rec = data[(cfg_name, det_name)]
            contrib = cum_A_Bqs * w_src * f_det * rec[qty] * 1e6
            det_val += contrib
            det_var += (contrib * rec[re_key]) ** 2
        total_uSv += det_val
        var_uSv2 += det_var
        by_det[det_name] = det_val

    return total_uSv, math.sqrt(var_uSv2), by_det


def main():
    root = pathlib.Path(__file__).resolve().parent.parent
    src_out = root / "build" / "output"
    csv_path = src_out / "decoupled_detectors_summary.csv"
    kg_csv = src_out / "kgamma_validation.csv"
    kg_txt = src_out / "kgamma_validation.txt"
    sched_path = root / "data" / "schedule_48h.json"
    macro_path = root / "macros" / "run_S03_decoupled_ellipsoid.mac"

    data = load_decoupled_csv(csv_path)
    with open(kg_csv, "r", encoding="utf-8") as f:
        kg = list(csv.DictReader(f))[-1]

    sched_hrs_A, sched_hrs_B = load_individual_hours_from_schedule(sched_path)

    # Define transparent decoupled trajectory variants
    # Variant 1 (PRIMARY MCNP-style): Fixed Bed Source -> Target uses own room + shared WC (handwashing inside WC as in CAD)
    #   Target B (Room B): Bed 33.0 h, Sofa 11.0 h, WC 3.5 h, CorridorB 0.5 h (never passes Room A!)
    #   Target A (Room A): Bed 33.0 h, Sofa 11.0 h, WC 3.5 h, CorridorA 0.15 h + CorridorB 0.35 h (MUST walk past Room B to WC!)
    var1_hrs_B = {"Bed_Target": 33.0, "Sofa_Target": 11.0, "WC": 3.5, "Sink": 0.0, "CorridorA": 0.0,  "CorridorB": 0.50}
    var1_hrs_A = {"Bed_Target": 33.0, "Sofa_Target": 11.0, "WC": 3.5, "Sink": 0.0, "CorridorA": 0.15, "CorridorB": 0.35}

    variants = [
        (
            "S03a_FixedBed_OwnRoomWC",
            "Nguon co dinh tai Giuong -> Dich sinh hoat buong rieng + WC chung (rua tay trong WC, khong qua Sink ngoai)",
            {"S03_A2B_SrcBedA": 1.0}, var1_hrs_B,
            {"S03_B2A_SrcBedB": 1.0}, var1_hrs_A,
        ),
        (
            "S03b_BedSofa_OwnRoomWC",
            "Nguon chia 75% Giuong + 25% Sofa -> Dich sinh hoat buong rieng + WC chung (nhu S03a)",
            {"S03_A2B_SrcBedA": 0.75, "S03_A2B_SrcSofaA": 0.25}, var1_hrs_B,
            {"S03_B2A_SrcBedB": 0.75, "S03_B2A_SrcSofaB": 0.25}, var1_hrs_A,
        ),
        (
            "S03c_FixedBed_WithSinkSchedule",
            "Nguon co dinh tai Giuong -> Dich dung dung ty le gio tu schedule_48h.json (co 1.0 h dung Sink phia A)",
            {"S03_A2B_SrcBedA": 1.0}, sched_hrs_B,
            {"S03_B2A_SrcBedB": 1.0}, sched_hrs_A,
        ),
    ]

    lines = []
    lines.append("=" * 106)
    lines.append("  BAO CAO KICH BAN S03: MO HINH TACH ROI (NGUON ELIP TUYEN GIAP 20.4 cm^3 -> DAU DO CAU R=150 mm)")
    lines.append("  Room: 4770 x 4170 mm (A: 2485 > B: 2285) | WC: 1475 x 1500 mm | Concrete 200 mm | 41,000,000 photons")
    lines.append("=" * 106)

    lines.append("\n[1] KIEM CHUAN K-GAMMA (1,000,000 photons)")
    lines.append("-" * 106)
    lines.append(f"  Verdict: {kg['verdict']} | Gamma_delta = {float(kg['gamma_delta_sim']):.5f} uGy*m^2/(MBq*h) (diff vs ref: {float(kg['diff_ref_pct']):+.2f}%) | H*(10) = {float(kg['gamma_hstar10_sim']):.5f}")

    lines.append("\n[2] SUAT LIEU TUC THOI TAI A0 = 5550 MBq TAI 6 VI TRI DAU DO (N = 10,000,000 photon / vi tri nguon)")
    lines.append("-" * 106)
    lines.append(f"  {'Run / Nguon':<18} {'Dau do dich':<14} {'Hits':>7} {'K_air(uGy/h)':>13} {'H*(10)(uSv/h)':>14} {'E_ISO(uSv/h)':>14} {'RE%(H*10)':>10}")
    lines.append("-" * 106)
    for cfg in ["S03_A2B_SrcBedA", "S03_B2A_SrcBedB", "S03_A2B_SrcSofaA", "S03_B2A_SrcSofaB"]:
        for det in ["Bed_Target", "Sofa_Target", "WC", "Sink", "CorridorA", "CorridorB"]:
            r = data[(cfg, det)]
            lines.append(
                f"  {cfg:<18} {det:<14} {r['hits']:>7d} {r['kair_rate']:>13.3f} {r['h10_rate']:>14.3f} {r['eiso_rate']:>14.3f} {100*r['h10_re']:>9.2f}%"
            )
        lines.append("-" * 106)

    lines.append("\n[3] TONG LIEU 48 GIO THEO 3 QUY LUAT SUY GIAM (HANG SO | VAT LY | HIEU DUNG)")
    lines.append("=" * 106)

    csv_rows = []
    for var_id, var_desc, srcA, hrsB, srcB, hrsA in variants:
        lines.append(f"\n>>> BIEN THE {var_id}: {var_desc}")
        lines.append(f"    Gio dich B (chieu A->B): " + ", ".join(f"{k}={v:.2f}h" for k, v in hrsB.items() if v > 0))
        lines.append(f"    Gio dich A (chieu B->A): " + ", ".join(f"{k}={v:.2f}h" for k, v in hrsA.items() if v > 0))
        lines.append("-" * 106)
        lines.append(
            f"  {'Mo hinh suy giam':<20} {'Chieu':<7} | {'H*(10) [uSv]':>17} | {'E_ISO [uSv]':>17} | {'K_air [uGy]':>17} | {'B->A vs A->B':>12}"
        )
        lines.append("-" * 106)

        for mid, mlabel, dfn in DECAY_MODELS:
            h_ab, he_ab, bd_ab = eval_variant(data, srcA, hrsB, dfn, "h10")
            e_ab, ee_ab, _     = eval_variant(data, srcA, hrsB, dfn, "eiso")
            k_ab, ke_ab, _     = eval_variant(data, srcA, hrsB, dfn, "kair")

            h_ba, he_ba, bd_ba = eval_variant(data, srcB, hrsA, dfn, "h10")
            e_ba, ee_ba, _     = eval_variant(data, srcB, hrsA, dfn, "eiso")
            k_ba, ke_ba, _     = eval_variant(data, srcB, hrsA, dfn, "kair")

            asym_h = 100.0 * (h_ba - h_ab) / h_ab if h_ab > 0 else 0.0
            asym_e = 100.0 * (e_ba - e_ab) / e_ab if e_ab > 0 else 0.0

            lines.append(
                f"  {mid:<20} {'A -> B':<7} | {h_ab:8.2f} +/- {he_ab:4.2f} | {e_ab:8.2f} +/- {ee_ab:4.2f} | {k_ab:8.2f} +/- {ke_ab:4.2f} | {'(baseline)':>12}"
            )
            lines.append(
                f"  {mid:<20} {'B -> A':<7} | {h_ba:8.2f} +/- {he_ba:4.2f} | {e_ba:8.2f} +/- {ee_ba:4.2f} | {k_ba:8.2f} +/- {ke_ba:4.2f} | {asym_h:+11.1f}%"
            )

            if mid == "PhysDecay_8.0228d":
                lines.append("     Dong gop H*(10) A->B: " + ", ".join(f"{k}={v:.1f} uSv ({100*v/h_ab:.1f}%)" for k, v in bd_ab.items() if v > 0.05))
                lines.append("     Dong gop H*(10) B->A: " + ", ".join(f"{k}={v:.1f} uSv ({100*v/h_ba:.1f}%)" for k, v in bd_ba.items() if v > 0.05))

            for dlabel, h, he, e, ee, k, ke, asym in [
                ("A -> B", h_ab, he_ab, e_ab, ee_ab, k_ab, ke_ab, 0.0),
                ("B -> A", h_ba, he_ba, e_ba, ee_ba, k_ba, ke_ba, asym_h),
            ]:
                csv_rows.append({
                    "variant": var_id,
                    "decay_model": mid,
                    "direction": dlabel,
                    "hstar10_uSv": f"{h:.3f}",
                    "hstar10_err_uSv": f"{he:.3f}",
                    "eiso_uSv": f"{e:.3f}",
                    "eiso_err_uSv": f"{ee:.3f}",
                    "kair_uGy": f"{k:.3f}",
                    "kair_err_uGy": f"{ke:.3f}",
                    "asym_B2A_vs_A2B_pct": f"{asym:+.2f}",
                })

    report_txt = "\n".join(lines) + "\n"
    print(report_txt)

    # Save into build/output first
    with open(src_out / "final_S03_48h_report.txt", "w", encoding="utf-8") as f:
        f.write(report_txt)
    with open(src_out / "final_S03_48h_report.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(csv_rows[0].keys()))
        w.writeheader()
        w.writerows(csv_rows)

    # Archive permanently without overwrite into results/S03_decoupled_thyroid_ellipsoid_detector_41M
    sid = "S03_decoupled_thyroid_ellipsoid_detector_41M"
    results_root = root / "results"
    dest = results_root / sid
    if dest.exists():
        print(f"[ERROR] Destination already exists (overwrite blocked): {dest}")
        sys.exit(2)

    (dest / "inputs").mkdir(parents=True, exist_ok=False)
    for fpath in [
        src_out / "decoupled_detectors_summary.csv",
        src_out / "final_S03_48h_report.txt",
        src_out / "final_S03_48h_report.csv",
        kg_txt, kg_csv,
    ]:
        if fpath.exists():
            shutil.copy2(fpath, dest / fpath.name)
    shutil.copy2(macro_path, dest / "inputs" / macro_path.name)
    shutil.copy2(sched_path, dest / "inputs" / sched_path.name)

    # Pick headline numbers (S03a_FixedBed_OwnRoomWC, PhysDecay_8.0228d, H*(10) and E_ISO) for registry
    def pick(var_id, mid, dlabel):
        return next(r for r in csv_rows if r["variant"] == var_id and r["decay_model"] == mid and r["direction"] == dlabel)

    p_phys_ab = pick("S03a_FixedBed_OwnRoomWC", "PhysDecay_8.0228d", "A -> B")
    p_phys_ba = pick("S03a_FixedBed_OwnRoomWC", "PhysDecay_8.0228d", "B -> A")
    p_const_ab = pick("S03a_FixedBed_OwnRoomWC", "ConstA0_48h", "A -> B")
    p_const_ba = pick("S03a_FixedBed_OwnRoomWC", "ConstA0_48h", "B -> A")
    p_teff_ab = pick("S03a_FixedBed_OwnRoomWC", "Teff_16.0h", "A -> B")
    p_teff_ba = pick("S03a_FixedBed_OwnRoomWC", "Teff_16.0h", "B -> A")

    timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    meta = {
        "scenario_id": sid,
        "category": "verification_decoupled",
        "archived_at": timestamp,
        "note": "Kich ban kiem chung tach roi (MCNP-style): 1 nguoi la nguon elip tuong duong tuyen giap (20.37 cm^3, bo qua tu the/tu hap thu co the), nguoi kia la dau do cau khong khi R=150 mm do H*(10), E_ISO, K_air tai 6 vi tri. Tinh day du 3 quy luat: Hang so, Vat ly (8.0228 d), Hieu dung (16.0 h).",
        "parameters": {
            "room_geometry": "Main 4770x4170 mm (A=2485 > B=2285), WC 1475x1500 mm (wall centerlines), H=3000 mm",
            "shielding": "All walls/partition/floor/ceiling: 200 mm G4_CONCRETE (rho=2.30 g/cm3); Main door 3 mm Pb; WC door 40 mm wood",
            "source_model": "Thyroid-equivalent tissue ellipsoid (semi-axes 22x13x17 mm, V=20.37 cm^3, G4_TISSUE_SOFT_ICRP), full 23-line I-131 ICRP 107 spectrum",
            "detector_model": "6 simultaneous spherical air detectors (R=150 mm, V=14,137 cm^3), track-length fluence -> K_air, H*(10) [ICRP 74], E_ISO [ICRP 74/116]",
            "total_photons": 41000000,
        },
        "kgamma_validation": {
            "verdict": kg["verdict"],
            "gamma_delta_sim": kg["gamma_delta_sim"],
            "diff_ref_pct": kg["diff_ref_pct"],
        },
        "headline_S03a_FixedBed_OwnRoomWC": {
            "ConstA0_48h_Hstar10_uSv": {"A_to_B": p_const_ab["hstar10_uSv"], "B_to_A": p_const_ba["hstar10_uSv"], "asym_pct": p_const_ba["asym_B2A_vs_A2B_pct"]},
            "PhysDecay_Hstar10_uSv":   {"A_to_B": p_phys_ab["hstar10_uSv"],  "B_to_A": p_phys_ba["hstar10_uSv"],  "asym_pct": p_phys_ba["asym_B2A_vs_A2B_pct"]},
            "Teff_16h_Hstar10_uSv":    {"A_to_B": p_teff_ab["hstar10_uSv"],  "B_to_A": p_teff_ba["hstar10_uSv"],  "asym_pct": p_teff_ba["asym_B2A_vs_A2B_pct"]},
            "PhysDecay_Eiso_uSv":      {"A_to_B": p_phys_ab["eiso_uSv"],     "B_to_A": p_phys_ba["eiso_uSv"]},
            "Teff_16h_Eiso_uSv":       {"A_to_B": p_teff_ab["eiso_uSv"],     "B_to_A": p_teff_ba["eiso_uSv"]},
        },
    }
    with open(dest / "METADATA.json", "w", encoding="utf-8") as f:
        json.dump(meta, f, indent=2, ensure_ascii=False)

    readme = [
        f"# Kịch bản: `{sid}`",
        "",
        f"- **Phân loại**: `verification_decoupled`",
        f"- **Thời điểm lưu**: `{timestamp}`",
        "- **Mục đích**: Kiểm chứng giả thuyết về nguyên nhân chênh lệch lớn $B \\to A > A \\to B$ và biên độ liều cao hơn trong ví dụ MCNP (`182` vs `230 µSv`) khi tách rời bài toán thành **Nguồn elip tuyến giáp cố định** ($20.37\\text{ cm}^3$, bỏ qua tự hấp thụ thân thể) chiếu lên **Đầu dò cầu di chuyển** ($R = 150\\text{ mm}$, đo $H^*(10)$, $E_{\\text{ISO}}$, $K_{\\text{air}}$).",
        "",
        "## Kết quả chính — Biến thể `S03a` (Nguồn cố định tại giường, đích sinh hoạt buồng riêng + WC chung)",
        "",
        "| Quy luật suy giảm | $A \\to B$ $H^*(10)$ ($\\mu$Sv) | $B \\to A$ $H^*(10)$ ($\\mu$Sv) | Chênh lệch $B\\to A$ vs $A\\to B$ | $A \\to B$ $E_{\\text{ISO}}$ ($\\mu$Sv) | $B \\to A$ $E_{\\text{ISO}}$ ($\\mu$Sv) |",
        "| :--- | :---: | :---: | :---: | :---: | :---: |",
        f"| **Hằng số ($A_0$ không giảm, 48 h)** | `{p_const_ab['hstar10_uSv']} ± {p_const_ab['hstar10_err_uSv']}` | `{p_const_ba['hstar10_uSv']} ± {p_const_ba['hstar10_err_uSv']}` | **`{p_const_ba['asym_B2A_vs_A2B_pct']}%`** | `{p_const_ab['eiso_uSv']}` | `{p_const_ba['eiso_uSv']}` |",
        f"| **Phân rã vật lý ($T_{{1/2}} = 8.0228\\text{{ d}}$)** | `{p_phys_ab['hstar10_uSv']} ± {p_phys_ab['hstar10_err_uSv']}` | `{p_phys_ba['hstar10_uSv']} ± {p_phys_ba['hstar10_err_uSv']}` | **`{p_phys_ba['asym_B2A_vs_A2B_pct']}%`** | `{p_phys_ab['eiso_uSv']}` | `{p_phys_ba['eiso_uSv']}` |",
        f"| **Suy giảm hiệu dụng ($T_{{\\text{{eff}}}} = 16.0\\text{{ h}}$)** | `{p_teff_ab['hstar10_uSv']} ± {p_teff_ab['hstar10_err_uSv']}` | `{p_teff_ba['hstar10_uSv']} ± {p_teff_ba['hstar10_err_uSv']}` | **`{p_teff_ba['asym_B2A_vs_A2B_pct']}%`** | `{p_teff_ab['eiso_uSv']}` | `{p_teff_ba['eiso_uSv']}` |",
        "",
        "Xem bảng đầy đủ cả 3 biến thể (`S03a`, `S03b`, `S03c`) tại `final_S03_48h_report.txt` và `final_S03_48h_report.csv`.",
    ]
    with open(dest / "README.md", "w", encoding="utf-8") as f:
        f.write("\n".join(readme) + "\n")

    # Append cleanly to master experiments_registry.csv & EXPERIMENTS_INDEX.md
    reg_csv = results_root / "experiments_registry.csv"
    reg_fields = [
        "scenario_id", "category", "primary_model", "archived_at", "total_photons", "kgamma_verdict",
        "A2B_edep_uSv", "A2B_edep_err", "A2B_tle_uSv", "A2B_tle_err",
        "B2A_edep_uSv", "B2A_edep_err", "B2A_tle_uSv", "B2A_tle_err",
        "note"
    ]
    with open(reg_csv, "r", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))

    # For S03: put H*(10) in edep column (labeled in note) and E_ISO in tle column, using PhysDecay_8.0228d on S03a
    rows.append({
        "scenario_id": sid,
        "category": "verification_decoupled",
        "primary_model": "S03a_PhysDecay_H10/Eiso",
        "archived_at": timestamp,
        "total_photons": "41000000",
        "kgamma_verdict": kg["verdict"],
        "A2B_edep_uSv": p_phys_ab["hstar10_uSv"],
        "A2B_edep_err": p_phys_ab["hstar10_err_uSv"],
        "A2B_tle_uSv":  p_phys_ab["eiso_uSv"],
        "A2B_tle_err":  p_phys_ab["eiso_err_uSv"],
        "B2A_edep_uSv": p_phys_ba["hstar10_uSv"],
        "B2A_edep_err": p_phys_ba["hstar10_err_uSv"],
        "B2A_tle_uSv":  p_phys_ba["eiso_uSv"],
        "B2A_tle_err":  p_phys_ba["eiso_err_uSv"],
        "note": f"Kiem chung tach roi (Nguon elip tuyen giap 20.4 cm3 -> Dau do cau R=150 mm). Cot trai=H*(10), cot phai=E_ISO (PhysDecay 8.0228d, S03a). B->A cao hon A->B {p_phys_ba['asym_B2A_vs_A2B_pct']}%; xem chi tiet Const/Phys/Teff trong README.",
    })
    with open(reg_csv, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=reg_fields)
        w.writeheader()
        w.writerows(rows)

    idx_lines = [
        "# Danh Mục Lưu Trữ & So Sánh Các Kịch Bản Mô Phỏng Geant4 ($^{131}\\text{I}$)",
        "",
        "> Mỗi kịch bản được lưu trong một thư mục độc lập dưới `results/<scenario_id>/`, kèm bản sao `inputs/` và `METADATA.json`. **Tuyệt đối không ghi đè** kịch bản cũ.",
        "",
        "| Mã kịch bản (`scenario_id`) | Phân loại | Mô hình suy giảm / Đại lượng | Tổng photon | $K_\\gamma$ | $A \\to B$ chính ($\\mu$Sv) | $A \\to B$ đối chiếu ($\\mu$Sv) | $B \\to A$ chính ($\\mu$Sv) | $B \\to A$ đối chiếu ($\\mu$Sv) | Ghi chú kịch bản |",
        "| :--- | :---: | :---: | ---: | :---: | :---: | :---: | :---: | :---: | :--- |",
    ]
    for r in rows:
        s_id = r["scenario_id"]
        idx_lines.append(
            f"| [`{s_id}`](./{s_id}/README.md) | `{r['category']}` | `{r['primary_model']}` | {int(r['total_photons']):,} | {r['kgamma_verdict']} | "
            f"{r['A2B_edep_uSv']} ± {r['A2B_edep_err']} | {r['A2B_tle_uSv']} ± {r['A2B_tle_err']} | "
            f"{r['B2A_edep_uSv']} ± {r['B2A_edep_err']} | {r['B2A_tle_uSv']} ± {r['B2A_tle_err']} | {r['note']} |"
        )
    with open(results_root / "EXPERIMENTS_INDEX.md", "w", encoding="utf-8") as f:
        f.write("\n".join(idx_lines) + "\n")

    print(f"\n[OK] Archived S03 cleanly -> {dest}")


if __name__ == "__main__":
    main()
