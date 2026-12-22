#!/usr/bin/env python3
"""
Post-processing calculator for I-131 2-Patient Isolation Room Geant4 Simulation.
Combines:
  1) K-gamma self-check validation (output/kgamma_validation.csv)
  2) Per-configuration Geant4 Effective Dose per decay (output/all_configs_summary.csv)
     supporting BOTH pure Analog Edep AND Track-Length Kerma Estimator (TLE) cross-check
  3) Clinical biokinetic clearance curves (THW 16.0h, Al Aamri 16.5h, Bi-exp DTC, rhTSH 10.5h)
  4) Option B (real-time 48h schedule) AND Option A (stationary time-weighted comparison)
Writes final reports directly into output/final_48h_dose_report.txt and .csv.
"""

import argparse
import csv
import json
import math
import os
import sys
from collections import defaultdict

LN2 = math.log(2.0)


def integral_mono_exp_hours(t1_h: float, t2_h: float, t_eff_h: float) -> float:
    """Analytical integral of exp(-ln2 * t / t_eff) from t1 to t2 [hours]."""
    lam = LN2 / t_eff_h
    return (math.exp(-lam * t1_h) - math.exp(-lam * t2_h)) / lam


def integral_bi_exp_hours(t1_h: float, t2_h: float,
                          f1: float, t1_eff: float,
                          f2: float, t2_eff: float) -> float:
    """Analytical integral of f1*exp(-l1*t) + f2*exp(-l2*t) from t1 to t2 [hours]."""
    return (f1 * integral_mono_exp_hours(t1_h, t2_h, t1_eff)
            + f2 * integral_mono_exp_hours(t1_h, t2_h, t2_eff))


BIOKINETIC_MODELS = [
    {
        "id": "THW_LeePark_16h",
        "label": "DTC THW Mono-exp (Lee & Park 2010, T_eff = 16.0 h)",
        "integral_h": lambda t1, t2: integral_mono_exp_hours(t1, t2, 16.0),
    },
    {
        "id": "THW_AlAamri_16.5h",
        "label": "DTC THW Mono-exp (Al Aamri 2019, T_eff = 16.5 h) [Conservative]",
        "integral_h": lambda t1, t2: integral_mono_exp_hours(t1, t2, 16.5),
    },
    {
        "id": "BiExp_DTC_FastSlow",
        "label": "DTC Bi-exponential (85% T1=11.5 h + 15% T2=96 h, Zhang/IAEA)",
        "integral_h": lambda t1, t2: integral_bi_exp_hours(t1, t2, 0.85, 11.5, 0.15, 96.0),
    },
    {
        "id": "rhTSH_Remy_10.5h",
        "label": "DTC rhTSH Mono-exp (Remy 2008, T_eff = 10.5 h)",
        "integral_h": lambda t1, t2: integral_mono_exp_hours(t1, t2, 10.5),
    },
    {
        "id": "PhysDecay_8.0228d",
        "label": "Physical Decay Only (NO biological clearance, T_1/2 = 8.0228 d = 192.5472 h, ICRP 107)",
        "integral_h": lambda t1, t2: integral_mono_exp_hours(t1, t2, 8.0228 * 24.0),
    },
    {
        "id": "ConstA0_UpperBound",
        "label": "Constant Activity Upper Bound (A(t) = A0 = const, no decay)",
        "integral_h": lambda t1, t2: (t2 - t1),
    },
]


def load_kgamma(path: str):
    if not os.path.exists(path):
        return None
    with open(path, "r", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    return rows[-1] if rows else None


def load_configs(path: str):
    """Load latest Geant4 run for each config_name."""
    if not os.path.exists(path):
        print(f"[ERROR] Missing Geant4 summary file: {path}")
        sys.exit(1)
    by_name = {}
    with open(path, "r", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            has_tle = "tle_eff_dose_Sv_per_decay" in row and row["tle_eff_dose_Sv_per_decay"] != ""
            by_name[row["config_name"]] = {
                "direction": row["direction"],
                "pos_A": row["pos_A"],
                "pos_B": row["pos_B"],
                "phantom_mode": row["phantom_mode"],
                "sex": row["sex"],
                "n_photons": int(float(row["n_photons"])),
                "n_decays": float(row["n_decays"]),
                "hit_events": int(float(row["target_hit_events"])),
                "e_Sv_per_decay": float(row["eff_dose_Sv_per_decay"]),
                "rel_err_pct": float(row["eff_rel_err_pct"]),
                "wb_Gy_per_decay": float(row["wb_dose_Gy_per_decay"]),
                "rate_A0_uSv_h": float(row["dose_rate_at_5550MBq_uSv_per_h"]),
                "has_tle": has_tle,
                "tle_hits": int(float(row["tle_hit_events"])) if has_tle else 0,
                "tle_Sv_per_decay": float(row["tle_eff_dose_Sv_per_decay"]) if has_tle else 0.0,
                "tle_rel_err_pct": float(row["tle_eff_rel_err_pct"]) if has_tle else 0.0,
                "tle_wb_Gy_per_decay": float(row["tle_wb_dose_Gy_per_decay"]) if has_tle else 0.0,
                "tle_rate_A0_uSv_h": float(row["tle_dose_rate_at_5550MBq_uSv_per_h"]) if has_tle else 0.0,
            }
    return by_name


def integrate_schedule(cfgs, slots, state_hours, total_sched_h, A0_Bq, model, pref, val_key, err_key):
    dose_B_uSv = 0.0
    var_B_uSv2 = 0.0
    contrib_by_state = defaultdict(float)

    for s in slots:
        cname = pref + s["state"]
        if cname not in cfgs:
            continue
        c = cfgs[cname]
        dt_A_Bqs = A0_Bq * model["integral_h"](s["t_start"], s["t_end"]) * 3600.0
        slot_uSv = dt_A_Bqs * c[val_key] * 1e6
        dose_B_uSv += slot_uSv
        contrib_by_state[s["state"]] += slot_uSv

    for st, st_uSv in contrib_by_state.items():
        cname = pref + st
        rel = cfgs[cname][err_key] / 100.0
        var_B_uSv2 += (st_uSv * rel) ** 2
    err_B_uSv = math.sqrt(var_B_uSv2)

    cum_A_Bqs = A0_Bq * model["integral_h"](0.0, 48.0) * 3600.0
    dose_A_uSv = 0.0
    var_A_uSv2 = 0.0
    for st, hrs in state_hours.items():
        cname = pref + st
        if cname not in cfgs:
            continue
        c = cfgs[cname]
        st_uSv = cum_A_Bqs * (hrs / total_sched_h) * c[val_key] * 1e6
        dose_A_uSv += st_uSv
        var_A_uSv2 += (st_uSv * (c[err_key] / 100.0)) ** 2
    err_A_uSv = math.sqrt(var_A_uSv2)

    return dose_B_uSv, err_B_uSv, dose_A_uSv, err_A_uSv, contrib_by_state


def main():
    parser = argparse.ArgumentParser(description="Compute 48h biokinetic doses from Geant4 outputs.")
    parser.add_argument("--input-dir", default="", help="Folder containing all_configs_summary.csv & kgamma_validation.csv (default: ./output)")
    parser.add_argument("--output-dir", default="", help="Folder to write final_48h_dose_report.txt/.csv (default: same as --input-dir)")
    parser.add_argument("--schedule", default="", help="Path to 48h schedule JSON (default: ./data/schedule_48h.json)")
    parser.add_argument("--primary-model", default="THW_LeePark_16h", help="Primary decay/biokinetic model ID to highlight breakdown for")
    parser.add_argument("--only-models", default="", help="Comma-separated model IDs to include (empty = all)")
    args = parser.parse_args()

    base_dir = os.getcwd()
    in_dir = args.input_dir if args.input_dir else os.path.join(base_dir, "output")
    out_dir = args.output_dir if args.output_dir else in_dir
    os.makedirs(out_dir, exist_ok=True)

    kgamma_path = os.path.join(in_dir, "kgamma_validation.csv")
    configs_path = os.path.join(in_dir, "all_configs_summary.csv")
    schedule_path = args.schedule if args.schedule else os.path.join(base_dir, "data", "schedule_48h.json")

    kg = load_kgamma(kgamma_path)
    cfgs = load_configs(configs_path)
    with open(schedule_path, "r", encoding="utf-8") as f:
        sched = json.load(f)

    A0_Bq = sched["A0_MBq"] * 1e6
    slots = sched["slots"]
    has_tle = any(c["has_tle"] for c in cfgs.values())

    total_sched_h = sum(s["t_end"] - s["t_start"] for s in slots)
    state_hours = defaultdict(float)
    for s in slots:
        state_hours[s["state"]] += (s["t_end"] - s["t_start"])

    lines = []
    lines.append("=" * 102)
    lines.append("  BAO CAO TONG HOP MO PHONG GEANT4 - LIEU HIEU DUNG I-131 PHONG CACH LY 2 GIUONG")
    lines.append("  Room: 4770 x 4170 mm (A: 2485 > B: 2285) | WC: 1475 x 1500 mm (tim tuong) | Concrete 200 mm")
    lines.append("  Phantom: Male Voxel 2x2x5 mm^3 (Skin ~2 mm, ~3.6-4.1 kg; Total ~73 kg) | A0 = 5550 MBq / 48 h")
    lines.append("=" * 102)

    # Section 1: K-Gamma Self-Check
    lines.append("\n[1] KIEM CHUAN HANG SO GAMMA (K-GAMMA SELF-CHECK)")
    lines.append("-" * 102)
    if kg:
        lines.append(f"  Trang thai kiem chuan  : {kg['verdict']}")
        lines.append(f"  So photon mo phong     : {int(float(kg['n_photons'])):,} (Tong yield = {float(kg['total_yield']):.5f} photon/decay)")
        lines.append(f"  Gamma_delta (Geant4)   : {float(kg['gamma_delta_sim']):.5f} +/- {float(kg['gamma_delta_err_pct']):.2f}% uGy*m^2/(MBq*h)")
        lines.append(f"  Gamma_delta (Chuan)    : {float(kg['gamma_delta_ref']):.5f} uGy*m^2/(MBq*h) [ICRP 107 / Smith & Stabin 2012]")
        lines.append(f"  Sai lech so voi chuan  : {float(kg['diff_ref_pct']):+.2f}%")
        lines.append(f"  Gamma_H*(10) (Geant4)  : {float(kg['gamma_hstar10_sim']):.5f} uSv*m^2/(MBq*h) [Chuan ~0.065-0.066]")
        lines.append(f"  Gamma_tissue (CPE Edep): {float(kg['gamma_tissue_cpe_sim']):.5f} +/- {float(kg['gamma_tissue_err_pct']):.2f}% uGy*m^2/(MBq*h) [Chuan ~0.058]")
    else:
        lines.append("  [CHUA CHAY] Khong tim thay output/kgamma_validation.csv.")

    # Section 2: Per-Configuration Instantaneous Effective Dose Rates
    lines.append("\n[2] SUAT LIEU HIEU DUNG TUC THOI TAI A0 = 5550 MBq THEO TUNG CAU HINH")
    lines.append("-" * 102)
    if has_tle:
        lines.append(
            f"  {'Cau hinh':<20} {'Chieu':<6} {'N_gamma':>10} {'Gio':>5} "
            f"{'Edep(uSv/h)':>11} {'RE%':>6} {'Hits':>8} | "
            f"{'TLE(uSv/h)':>11} {'RE%':>6} {'TLE/Edep':>8}"
        )
    else:
        lines.append(f"  {'Cau hinh':<22} {'Chieu':<7} {'Thoi gian(h)':>12} {'Suat lieu(uSv/h)':>17} {'Sai so(%)':>10} {'Hits':>8}")
    lines.append("-" * 102)
    for state in sorted(state_hours.keys()):
        hrs = state_hours[state]
        for pref, dlabel in [("A2B_", "A->B"), ("B2A_", "B->A")]:
            cname = pref + state
            if cname in cfgs:
                c = cfgs[cname]
                if has_tle:
                    ratio = (c["tle_rate_A0_uSv_h"] / c["rate_A0_uSv_h"]) if c["rate_A0_uSv_h"] > 0 else 0.0
                    lines.append(
                        f"  {cname:<20} {dlabel:<6} {c['n_photons']:>10,d} {hrs:>5.2f} "
                        f"{c['rate_A0_uSv_h']:>11.4f} {c['rel_err_pct']:>5.2f}% {c['hit_events']:>8d} | "
                        f"{c['tle_rate_A0_uSv_h']:>11.4f} {c['tle_rel_err_pct']:>5.2f}% {ratio:>8.3f}"
                    )
                else:
                    lines.append(
                        f"  {cname:<22} {dlabel:<7} {hrs:>12.2f} {c['rate_A0_uSv_h']:>17.4f} {c['rel_err_pct']:>9.2f}% {c['hit_events']:>8d}"
                    )

    # Section 3: Total 48-Hour Integrated Effective Dose across Biokinetic Models
    lines.append("\n[3] TONG LIEU HIEU DUNG TICH LUY TRONG 48 GIO (OPTION B: THOI GIAN THUC vs OPTION A: TINH)")
    lines.append(f"    Tong thoi gian lich sinh hoat: {total_sched_h:.2f} h")
    lines.append("-" * 102)

    csv_rows = []
    allowed_ids = [x.strip() for x in args.only_models.split(",") if x.strip()] if args.only_models else []
    models_to_run = [m for m in BIOKINETIC_MODELS if (not allowed_ids or m["id"] in allowed_ids)]
    for model in models_to_run:
        int_48h_s = model["integral_h"](0.0, 48.0) * 3600.0
        cum_A_Bqs = A0_Bq * int_48h_s
        prim_tag = " [PRIMARY]" if model["id"] == args.primary_model else ""

        lines.append(f"\n  >> {model['label']}{prim_tag}")
        lines.append(f"     Hoat do tich phan A_tilde(48h) = {cum_A_Bqs:.4e} Bq*s (Tich phan = {int_48h_s/3600.0:.3f} h)")

        for pref, dlabel in [("A2B_", "A -> B"), ("B2A_", "B -> A")]:
            dB, eB, dA, eA, contrib = integrate_schedule(
                cfgs, slots, state_hours, total_sched_h, A0_Bq, model, pref,
                "e_Sv_per_decay", "rel_err_pct"
            )
            relB = (100.0 * eB / dB) if dB > 0 else 0.0
            lines.append(
                f"     [{dlabel}] Analog Edep | Option B: {dB:7.2f} +/- {eB:4.2f} uSv ({relB:.2f}%)"
                f"  | Option A: {dA:7.2f} +/- {eA:4.2f} uSv"
            )
            dB_tle = eB_tle = dA_tle = eA_tle = 0.0
            if has_tle:
                dB_tle, eB_tle, dA_tle, eA_tle, contrib_tle = integrate_schedule(
                    cfgs, slots, state_hours, total_sched_h, A0_Bq, model, pref,
                    "tle_Sv_per_decay", "tle_rel_err_pct"
                )
                relB_tle = (100.0 * eB_tle / dB_tle) if dB_tle > 0 else 0.0
                diff_pct = 100.0 * (dB_tle - dB) / dB if dB > 0 else 0.0
                lines.append(
                    f"     [{dlabel}] TLE Kerma   | Option B: {dB_tle:7.2f} +/- {eB_tle:4.2f} uSv ({relB_tle:.2f}%)"
                    f"  | Option A: {dA_tle:7.2f} +/- {eA_tle:4.2f} uSv  (TLE vs Edep: {diff_pct:+.2f}%)"
                )

            if model["id"] == args.primary_model:
                top4 = sorted(contrib.items(), key=lambda kv: kv[1], reverse=True)[:5]
                top_str = ", ".join(
                    f"{k}: {v:.2f} uSv ({100.0*v/dB if dB>0 else 0:.1f}%)"
                    for k, v in top4
                )
                lines.append(f"              Dong gop chinh (Edep, Opt B): {top_str}")

            csv_rows.append({
                "biokinetic_model": model["id"],
                "cum_activity_Bqs": f"{cum_A_Bqs:.4e}",
                "direction": dlabel,
                "optionB_edep_uSv": f"{dB:.3f}",
                "optionB_edep_err_uSv": f"{eB:.3f}",
                "optionA_edep_uSv": f"{dA:.3f}",
                "optionA_edep_err_uSv": f"{eA:.3f}",
                "optionB_tle_uSv": f"{dB_tle:.3f}",
                "optionB_tle_err_uSv": f"{eB_tle:.3f}",
                "optionA_tle_uSv": f"{dA_tle:.3f}",
                "optionA_tle_err_uSv": f"{eA_tle:.3f}",
                "kgamma_verdict": kg["verdict"] if kg else "N/A",
                "kgamma_sim_uGy_m2_MBq_h": kg["gamma_delta_sim"] if kg else "N/A",
            })

    lines.append("\n" + "=" * 102)
    lines.append("  Ghi chu tham chieu an toan buc xa (IAEA SSG-46 / ICRP 103):")
    lines.append("  - Gioi han lieu cong chung: 1000 uSv/nam (1 mSv/nam); rang buoc dien hinh: 300 uSv/dot.")
    lines.append("=" * 102)

    report_text = "\n".join(lines)
    print(report_text)

    out_txt = os.path.join(out_dir, "final_48h_dose_report.txt")
    with open(out_txt, "w", encoding="utf-8") as f:
        f.write(report_text + "\n")

    out_csv = os.path.join(out_dir, "final_48h_dose_report.csv")
    with open(out_csv, "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(csv_rows[0].keys()))
        writer.writeheader()
        writer.writerows(csv_rows)

    print(f"\n[Saved] {out_txt}")
    print(f"[Saved] {out_csv}")


if __name__ == "__main__":
    main()
