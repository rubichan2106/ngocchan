#include "RunAction.hh"
#include "DetectorConstruction.hh"
#include "PrimaryGeneratorAction.hh"
#include "SimRun.hh"
#include "I131Spectrum.hh"
#include "ICRP103Organs.hh"

#include "G4Run.hh"
#include "G4SystemOfUnits.hh"

#include <cmath>
#include <filesystem>
#include <fstream>
#include <iomanip>
#include <iostream>

RunAction::RunAction(const DetectorConstruction* det)
  : fDetector(det)
{}

G4Run* RunAction::GenerateRun() {
  return new SimRun();
}

void RunAction::BeginOfRunAction(const G4Run*) {
  if (IsMaster()) {
    std::filesystem::create_directories("output");
    if (fDetector->GetSimMode() == "room") {
      G4double wTh = SourceOrganWeights::thyroid.load();
      G4double wBl = SourceOrganWeights::bladder.load();
      G4double wSt = SourceOrganWeights::stomach.load();
      G4double wSa = SourceOrganWeights::salivary.load();
      G4double wWb = SourceOrganWeights::wholeBody.load();
      G4double s = wTh + wBl + wSt + wSa + wWb;
      if (s <= 0.0) s = 1.0;
      G4cout << "[RunAction] Starting config '" << fDetector->GetConfigName()
             << "' | Source organ weights: Thyroid=" << (100.0 * wTh / s)
             << "%, Bladder=" << (100.0 * wBl / s)
             << "%, Stomach=" << (100.0 * wSt / s)
             << "%, Salivary=" << (100.0 * wSa / s)
             << "%, WholeBody=" << (100.0 * wWb / s) << "%" << G4endl;
    }
  }
}

void RunAction::EndOfRunAction(const G4Run* aRun) {
  if (!IsMaster()) return;

  G4long nEvents = aRun->GetNumberOfEvent();
  if (nEvents <= 0) return;

  const auto* run = static_cast<const SimRun*>(aRun);
  const G4String& mode = fDetector->GetSimMode();
  if (mode == "kgamma") {
    ReportKGammaResults(run, nEvents);
  } else if (mode == "decoupled") {
    ReportDecoupledResults(run, nEvents);
  } else {
    ReportRoomResults(run, nEvents);
  }
}

void RunAction::ReportKGammaResults(const SimRun* run, G4long nEvents) const {
  const G4double totalYield = I131Data::GetTotalPhotonYield();
  const G4double nDecays    = static_cast<G4double>(nEvents) / totalYield;
  const G4double R_m        = fDetector->GetKGammaRadiusM();
  const G4double toConst    = 3.6e15 * R_m * R_m;

  const G4double kMeanPerEvent = run->GetKAirSum() / nEvents;
  const G4double kVarPerEvent  = std::max(0.0, run->GetKAirSum2() / nEvents - kMeanPerEvent * kMeanPerEvent);
  const G4double kRelErr       = (run->GetKAirSum() > 0.0)
                                 ? (std::sqrt(kVarPerEvent / nEvents) / kMeanPerEvent) : 0.0;

  const G4double gammaDelta_sim   = (run->GetKAirSum() / nDecays) * toConst;
  const G4double gammaHstar10_sim = (run->GetHStarSum() / nDecays) * toConst;

  const G4double mCoreKg = fDetector->GetKGammaTissueShellMassKg();
  const G4double rCoreM  = 1.007;
  const G4double dTissuePerDecay = (mCoreKg > 0.0) ? (run->GetTissueShellEdep() / (mCoreKg * nDecays)) : 0.0;
  const G4double gammaTissue_sim = dTissuePerDecay * 3.6e15 * rCoreM * rCoreM;
  const G4double eMean = run->GetTissueShellEdep() / nEvents;
  const G4double eVar  = std::max(0.0, run->GetTissueShellEdep2() / nEvents - eMean * eMean);
  const G4double tRelErr = (run->GetTissueShellEdep() > 0.0)
                           ? (std::sqrt(eVar / nEvents) / eMean) : 0.0;

  const G4double gammaDelta_ana   = I131Data::ComputeAnalyticalKgamma_uGy_m2_MBq_h(20.0);
  const G4double gammaHstar10_ana = I131Data::ComputeAnalyticalHstar10_uSv_m2_MBq_h(20.0);
  const G4double gammaDelta_ref   = 0.0522;

  const G4double diffAnaPct = 100.0 * (gammaDelta_sim - gammaDelta_ana) / gammaDelta_ana;
  const G4double diffRefPct = 100.0 * (gammaDelta_sim - gammaDelta_ref) / gammaDelta_ref;
  const G4bool passed = (std::abs(diffAnaPct) < 2.0) && (std::abs(diffRefPct) < 3.0);

  std::ostringstream oss;
  oss << std::fixed << std::setprecision(5);
  oss << "\n========================================================================\n"
      << "         I-131 K-GAMMA (GAMMA CONSTANT) SELF-CHECK REPORT\n"
      << "========================================================================\n"
      << "  Simulated photons      : " << nEvents << "\n"
      << "  Total photon yield/dec : " << totalYield << " (full ICRP 107 spectrum, "
      << I131Data::GetSpectrum().size() << " lines)\n"
      << "  Equivalent I-131 decays: " << std::setprecision(1) << nDecays << "\n"
      << "  1 m sphere crossings   : " << run->GetKGammaCrossings() << "\n"
      << std::setprecision(5)
      << "------------------------------------------------------------------------\n"
      << "  [Method 1: Air Kerma Rate Constant Gamma_delta (delta = 20 keV)]\n"
      << "    Geant4 Simulated     : " << gammaDelta_sim << " +/- "
      << (gammaDelta_sim * kRelErr) << " uGy*m^2/(MBq*h) ("
      << std::setprecision(2) << (100.0 * kRelErr) << "%)\n"
      << std::setprecision(5)
      << "    Analytical (ICRP 107): " << gammaDelta_ana << " uGy*m^2/(MBq*h)\n"
      << "    Literature Reference : " << gammaDelta_ref << " uGy*m^2/(MBq*h) [Smith & Stabin 2012]\n"
      << std::setprecision(2)
      << "    Diff vs Analytical   : " << diffAnaPct << "%\n"
      << "    Diff vs Literature   : " << diffRefPct << "%\n"
      << std::setprecision(5)
      << "------------------------------------------------------------------------\n"
      << "  [Method 1b: Ambient Dose Equivalent Constant Gamma_H*(10)]\n"
      << "    Geant4 Simulated     : " << gammaHstar10_sim << " uSv*m^2/(MBq*h)\n"
      << "    Analytical (ICRP 74) : " << gammaHstar10_ana << " uSv*m^2/(MBq*h) [Ref ~0.065-0.066]\n"
      << "------------------------------------------------------------------------\n"
      << "  [Method 2: Direct Edep in Soft-Tissue CPE Shell at R = 1.007 m]\n"
      << "    Geant4 Simulated     : " << gammaTissue_sim << " +/- "
      << (gammaTissue_sim * tRelErr) << " uGy*m^2/(MBq*h) ("
      << std::setprecision(2) << (100.0 * tRelErr) << "%)\n"
      << "    Expected (~1.11*Kair): ~0.0580 uGy*m^2/(MBq*h)\n"
      << "------------------------------------------------------------------------\n"
      << "  VERDICT: " << (passed ? "PASS (Source spectrum, yield & dose units VERIFIED!)"
                                : "WARNING / CHECK REQUIRED (Deviation > 3%)") << "\n"
      << "========================================================================\n";

  G4cout << oss.str() << G4endl;

  std::ofstream ftxt("output/kgamma_validation.txt");
  ftxt << oss.str();

  std::ofstream fcsv("output/kgamma_validation.csv");
  fcsv << "n_photons,total_yield,n_decays,gamma_delta_sim,gamma_delta_err_pct,"
       << "gamma_delta_analytical,gamma_delta_ref,diff_ref_pct,"
       << "gamma_hstar10_sim,gamma_tissue_cpe_sim,gamma_tissue_err_pct,verdict\n"
       << std::setprecision(6)
       << nEvents << "," << totalYield << "," << nDecays << ","
       << gammaDelta_sim << "," << (100.0 * kRelErr) << ","
       << gammaDelta_ana << "," << gammaDelta_ref << "," << diffRefPct << ","
       << gammaHstar10_sim << "," << gammaTissue_sim << "," << (100.0 * tRelErr) << ","
       << (passed ? "PASS" : "CHECK") << "\n";
}

void RunAction::ReportRoomResults(const SimRun* run, G4long nEvents) const {
  const auto* tgt = fDetector->GetTargetPhantomData();
  if (!tgt) return;

  const G4double totalYield = I131Data::GetTotalPhotonYield();
  const G4double nDecays    = static_cast<G4double>(nEvents) / totalYield;

  // 1) Analog Edep Effective Dose [Sv / (Bq*s)]
  const G4double effDosePerDecay = run->GetEffDoseSum() / nDecays;
  const G4double effMeanEv       = run->GetEffDoseSum() / nEvents;
  const G4double effVarEv        = std::max(0.0, run->GetEffDoseSum2() / nEvents - effMeanEv * effMeanEv);
  const G4double effRelErr       = (run->GetEffDoseSum() > 0.0)
                                   ? (std::sqrt(effVarEv / nEvents) / effMeanEv) : 0.0;

  // 2) Track-Length Kerma Estimator (TLE) Effective Dose [Sv / (Bq*s)]
  const G4double tleEffPerDecay  = run->GetTleEffDoseSum() / nDecays;
  const G4double tleMeanEv       = run->GetTleEffDoseSum() / nEvents;
  const G4double tleVarEv        = std::max(0.0, run->GetTleEffDoseSum2() / nEvents - tleMeanEv * tleMeanEv);
  const G4double tleRelErr       = (run->GetTleEffDoseSum() > 0.0)
                                   ? (std::sqrt(tleVarEv / nEvents) / tleMeanEv) : 0.0;

  // Instantaneous effective dose rate at A0 = 5550 MBq (150 mCi) [uSv/h]
  constexpr G4double A0_Bq = 5.55e9;
  const G4double doseRateA0_uSv_h    = effDosePerDecay * A0_Bq * 3600.0 * 1e6;
  const G4double tleDoseRateA0_uSv_h = tleEffPerDecay  * A0_Bq * 3600.0 * 1e6;

  // Whole-body average absorbed dose per decay [Gy / (Bq*s)]
  G4double totalEdepJ = 0.0, totalTleJ = 0.0;
  for (int i = 1; i < ICRP103::kNumOrgans; ++i) {
    totalEdepJ += run->GetOrganEdep()[i];
    totalTleJ  += run->GetOrganTle()[i];
  }
  const G4double wbDosePerDecay = (tgt->totalBodyMassKg > 0.0)
                                  ? (totalEdepJ / (tgt->totalBodyMassKg * nDecays)) : 0.0;
  const G4double wbTlePerDecay  = (tgt->totalBodyMassKg > 0.0)
                                  ? (totalTleJ  / (tgt->totalBodyMassKg * nDecays)) : 0.0;

  const G4String& cfg = fDetector->GetConfigName();
  const G4String direction = (fDetector->GetSourcePatient() == "A") ? "A_to_B" : "B_to_A";

  // Write detailed per-organ CSV (both Analog Edep and TLE)
  std::string organCsvPath = "output/config_" + std::string(cfg.c_str()) + ".csv";
  std::ofstream fOrg(organCsvPath);
  fOrg << "organ_id,organ_name,wT,mass_kg,dose_Sv_per_decay,rel_err_pct,wT_x_HT_Sv_per_decay,"
       << "tle_dose_Sv_per_decay,tle_rel_err_pct,tle_wT_x_HT_Sv_per_decay\n";

  const auto& tbl = ICRP103::GetOrganTable();
  for (int i = 1; i < ICRP103::kNumOrgans; ++i) {
    G4double ed  = run->GetOrganEdep()[i];
    G4double ed2 = run->GetOrganEdep2()[i];
    G4double tl  = run->GetOrganTle()[i];
    G4double tl2 = run->GetOrganTle2()[i];
    G4double mKg = tgt->organMassKg[i];

    G4double HT      = (mKg > 0.0) ? (ed / (mKg * nDecays)) : 0.0;
    G4double meanEv  = ed / nEvents;
    G4double varEv   = std::max(0.0, ed2 / nEvents - meanEv * meanEv);
    G4double rErr    = (ed > 0.0) ? (100.0 * std::sqrt(varEv / nEvents) / meanEv) : 0.0;

    G4double HT_tle  = (mKg > 0.0) ? (tl / (mKg * nDecays)) : 0.0;
    G4double meanTle = tl / nEvents;
    G4double varTle  = std::max(0.0, tl2 / nEvents - meanTle * meanTle);
    G4double rErrTle = (tl > 0.0) ? (100.0 * std::sqrt(varTle / nEvents) / meanTle) : 0.0;

    fOrg << i << "," << tbl[i].name << "," << tbl[i].wT << ","
         << std::fixed << std::setprecision(5) << mKg << ","
         << std::scientific << std::setprecision(6) << HT << ","
         << std::fixed << std::setprecision(2) << rErr << ","
         << std::scientific << std::setprecision(6) << (tbl[i].wT * HT) << ","
         << std::scientific << std::setprecision(6) << HT_tle << ","
         << std::fixed << std::setprecision(2) << rErrTle << ","
         << std::scientific << std::setprecision(6) << (tbl[i].wT * HT_tle) << "\n";
  }

  // Append summary row to output/all_configs_summary.csv
  const std::string sumPath = "output/all_configs_summary.csv";
  bool needHeader = !std::filesystem::exists(sumPath) || std::filesystem::file_size(sumPath) == 0;
  std::ofstream fSum(sumPath, std::ios::app);
  if (needHeader) {
    fSum << "config_name,direction,pos_A,pos_B,phantom_mode,sex,n_photons,n_decays,"
         << "target_hit_events,eff_dose_Sv_per_decay,eff_rel_err_pct,"
         << "wb_dose_Gy_per_decay,dose_rate_at_5550MBq_uSv_per_h,"
         << "tle_hit_events,tle_eff_dose_Sv_per_decay,tle_eff_rel_err_pct,"
         << "tle_wb_dose_Gy_per_decay,tle_dose_rate_at_5550MBq_uSv_per_h\n";
  }
  fSum << cfg << "," << direction << ","
       << fDetector->GetPatientAPos() << "," << fDetector->GetPatientBPos() << ","
       << tgt->modeUsed << "," << tgt->sex << ","
       << nEvents << "," << std::fixed << std::setprecision(1) << nDecays << ","
       << run->GetTargetHitEvents() << ","
       << std::scientific << std::setprecision(6) << effDosePerDecay << ","
       << std::fixed << std::setprecision(2) << (100.0 * effRelErr) << ","
       << std::scientific << std::setprecision(6) << wbDosePerDecay << ","
       << std::fixed << std::setprecision(4) << doseRateA0_uSv_h << ","
       << run->GetTargetTleEvents() << ","
       << std::scientific << std::setprecision(6) << tleEffPerDecay << ","
       << std::fixed << std::setprecision(2) << (100.0 * tleRelErr) << ","
       << std::scientific << std::setprecision(6) << wbTlePerDecay << ","
       << std::fixed << std::setprecision(4) << tleDoseRateA0_uSv_h << "\n";

  G4cout << "\n------------------------------------------------------------------------\n"
         << " [Result] " << cfg << " (" << direction << " | A=" << fDetector->GetPatientAPos()
         << ", B=" << fDetector->GetPatientBPos() << ")\n"
         << "   Analog Edep Hits        : " << run->GetTargetHitEvents() << " / " << nEvents
         << "  | TLE Traversals: " << run->GetTargetTleEvents() << "\n"
         << "   Effective Dose (Edep)   : " << std::scientific << std::setprecision(4)
         << effDosePerDecay << " Sv/(Bq*s) (+/- " << std::fixed << std::setprecision(2)
         << (100.0 * effRelErr) << "%) -> " << std::setprecision(3) << doseRateA0_uSv_h << " uSv/h\n"
         << "   Effective Dose (TLE)    : " << std::scientific << std::setprecision(4)
         << tleEffPerDecay << " Sv/(Bq*s) (+/- " << std::fixed << std::setprecision(2)
         << (100.0 * tleRelErr) << "%) -> " << std::setprecision(3) << tleDoseRateA0_uSv_h << " uSv/h\n"
         << "   Saved organ table       : " << organCsvPath << "\n"
         << "------------------------------------------------------------------------" << G4endl;
}

void RunAction::ReportDecoupledResults(const SimRun* run, G4long nEvents) const {
  const G4double totalYield = I131Data::GetTotalPhotonYield();
  const G4double nDecays    = static_cast<G4double>(nEvents) / totalYield;
  constexpr G4double A0_Bq  = 5.55e9;
  constexpr G4double toRate = A0_Bq * 3600.0 * 1e6; // Sv/decay -> uSv/h at 5550 MBq

  const G4String& cfg = fDetector->GetConfigName();
  const G4String direction = (fDetector->GetSourcePatient() == "A") ? "A_to_B" : "B_to_A";
  const G4String srcPos = (fDetector->GetSourcePatient() == "A")
                          ? fDetector->GetPatientAPos() : fDetector->GetPatientBPos();

  const std::string outCsv = "output/decoupled_detectors_summary.csv";
  bool needHeader = !std::filesystem::exists(outCsv) || std::filesystem::file_size(outCsv) == 0;
  std::ofstream fOut(outCsv, std::ios::app);
  if (needHeader) {
    fOut << "config_name,direction,source_pos,detector_id,detector_name,n_photons,n_decays,det_hits,"
         << "kair_Gy_per_decay,kair_rel_err_pct,kair_rate_uGy_h,"
         << "hstar10_Sv_per_decay,hstar10_rel_err_pct,hstar10_rate_uSv_h,"
         << "eiso_Sv_per_decay,eiso_rel_err_pct,eiso_rate_uSv_h\n";
  }

  G4cout << "\n========================================================================\n"
         << " [Decoupled S03 Result] " << cfg << " (" << direction << " | Source at " << srcPos
         << " | N=" << nEvents << ")\n"
         << "   Detector        Hits     K_air(uGy/h)   H*(10)(uSv/h)   E_ISO(uSv/h)   RE%(H*10)\n"
         << "------------------------------------------------------------------------\n";

  for (G4int d = 0; d < DetectorConstruction::kNumDecoupledDets; ++d) {
    G4double sumK = run->GetDetKAir()[d],  sumK2 = run->GetDetKAir2()[d];
    G4double sumH = run->GetDetHStar()[d], sumH2 = run->GetDetHStar2()[d];
    G4double sumE = run->GetDetEIso()[d],  sumE2 = run->GetDetEIso2()[d];
    G4long   hits = run->GetDetHits()[d];

    auto calcRelErrPct = [&](G4double s, G4double s2) -> G4double {
      if (s <= 0.0) return 0.0;
      G4double m = s / nEvents;
      G4double v = std::max(0.0, s2 / nEvents - m * m);
      return 100.0 * std::sqrt(v / nEvents) / m;
    };

    G4double kPerDec = sumK / nDecays;
    G4double hPerDec = sumH / nDecays;
    G4double ePerDec = sumE / nDecays;
    G4double kRE = calcRelErrPct(sumK, sumK2);
    G4double hRE = calcRelErrPct(sumH, sumH2);
    G4double eRE = calcRelErrPct(sumE, sumE2);

    const char* dname = DetectorConstruction::GetDecoupledDetName(d);
    fOut << cfg << "," << direction << "," << srcPos << "," << d << "," << dname << ","
         << nEvents << "," << std::fixed << std::setprecision(1) << nDecays << "," << hits << ","
         << std::scientific << std::setprecision(6) << kPerDec << ","
         << std::fixed << std::setprecision(2) << kRE << ","
         << std::fixed << std::setprecision(4) << (kPerDec * toRate) << ","
         << std::scientific << std::setprecision(6) << hPerDec << ","
         << std::fixed << std::setprecision(2) << hRE << ","
         << std::fixed << std::setprecision(4) << (hPerDec * toRate) << ","
         << std::scientific << std::setprecision(6) << ePerDec << ","
         << std::fixed << std::setprecision(2) << eRE << ","
         << std::fixed << std::setprecision(4) << (ePerDec * toRate) << "\n";

    G4cout << "   " << std::left << std::setw(14) << dname
           << std::right << std::setw(7) << hits
           << std::fixed << std::setprecision(3)
           << std::setw(13) << (kPerDec * toRate)
           << std::setw(15) << (hPerDec * toRate)
           << std::setw(15) << (ePerDec * toRate)
           << std::setprecision(2) << std::setw(10) << hRE << "%\n";
  }
  G4cout << "========================================================================" << G4endl;
}
