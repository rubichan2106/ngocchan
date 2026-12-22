#ifndef I131SPECTRUM_HH
#define I131SPECTRUM_HH

#include "G4Types.hh"
#include "G4SystemOfUnits.hh"
#include "Randomize.hh"

#include <vector>
#include <cmath>
#include <algorithm>

namespace I131Data {

struct PhotonLine {
  G4double energy_keV;
  G4double yieldPerDecay; // Absolute intensity per disintegration
  const char* label;
};

// Complete I-131 photon emission spectrum (Gamma + Xe characteristic X-rays)
// Reference: ICRP Publication 107 / ENSDF (NuDat 3.0 / LNHB)
inline const std::vector<PhotonLine>& GetSpectrum() {
  static const std::vector<PhotonLine> lines = {
    // Characteristic Xe L and K X-rays (from internal conversion)
    {  4.110, 0.005100, "Xe_L_Xray"  },
    { 29.458, 0.013600, "Xe_Ka2"     },
    { 29.779, 0.025200, "Xe_Ka1"     },
    { 33.562, 0.002330, "Xe_Kb3"     },
    { 33.624, 0.004510, "Xe_Kb1"     },
    { 34.415, 0.001450, "Xe_Kb2"     },
    // Gamma-ray transitions (I-131 -> Xe-131)
    { 80.185, 0.026200, "Gamma_80"   },
    { 85.900, 0.000009, "Gamma_86"   },
    {177.214, 0.002700, "Gamma_177"  },
    {232.180, 0.000032, "Gamma_232"  },
    {272.498, 0.000578, "Gamma_272"  },
    {284.305, 0.061200, "Gamma_284"  },
    {302.400, 0.000047, "Gamma_302"  },
    {318.088, 0.000776, "Gamma_318"  },
    {324.651, 0.000212, "Gamma_325a" },
    {325.789, 0.002740, "Gamma_326"  },
    {358.400, 0.000160, "Gamma_358"  },
    {364.489, 0.815000, "Gamma_364"  },
    {404.814, 0.000547, "Gamma_405"  },
    {503.004, 0.003600, "Gamma_503"  },
    {636.989, 0.071600, "Gamma_637"  },
    {642.719, 0.002170, "Gamma_643"  },
    {722.911, 0.017730, "Gamma_723"  }
  };
  return lines;
}

// Total photon yield per nuclear disintegration (sum of all intensities)
inline G4double GetTotalPhotonYield() {
  static G4double total = []() {
    G4double s = 0.0;
    for (const auto& l : GetSpectrum()) s += l.yieldPerDecay;
    return s;
  }();
  return total;
}

// Cumulative distribution function for exact discrete sampling
inline const std::vector<G4double>& GetSpectrumCDF() {
  static const std::vector<G4double> cdf = []() {
    const auto& lines = GetSpectrum();
    const G4double total = GetTotalPhotonYield();
    std::vector<G4double> c;
    c.reserve(lines.size());
    G4double acc = 0.0;
    for (const auto& l : lines) {
      acc += l.yieldPerDecay / total;
      c.push_back(acc);
    }
    if (!c.empty()) c.back() = 1.0;
    return c;
  }();
  return cdf;
}

// Sample a photon energy (in Geant4 internal energy units) from exact I-131 spectrum
inline G4double SamplePhotonEnergy() {
  const auto& lines = GetSpectrum();
  const auto& cdf = GetSpectrumCDF();
  G4double u = G4UniformRand();
  auto it = std::lower_bound(cdf.begin(), cdf.end(), u);
  size_t idx = (it == cdf.end()) ? (lines.size() - 1) : static_cast<size_t>(it - cdf.begin());
  return lines[idx].energy_keV * keV;
}

// NIST XCOM mass energy-absorption coefficient (mu_en/rho) for Dry Air [m^2/kg]
// Reference: Hubbell & Seltzer (NIST Standard Reference Database 126)
inline G4double GetAirMuEnOverRho_m2PerKg(G4double energy_keV) {
  struct Point { G4double E; G4double mu; }; // mu in cm^2/g
  static const Point tbl[] = {
    {  10.0, 4.74200 },
    {  15.0, 1.33400 },
    {  20.0, 0.53890 },
    {  30.0, 0.15370 },
    {  40.0, 0.06833 },
    {  50.0, 0.04098 },
    {  60.0, 0.03041 },
    {  80.0, 0.02407 },
    { 100.0, 0.02325 },
    { 150.0, 0.02496 },
    { 200.0, 0.02672 },
    { 300.0, 0.02872 },
    { 400.0, 0.02949 },
    { 500.0, 0.02966 },
    { 600.0, 0.02953 },
    { 800.0, 0.02882 },
    {1000.0, 0.02789 }
  };
  constexpr size_t N = sizeof(tbl) / sizeof(tbl[0]);
  if (energy_keV <= tbl[0].E) return tbl[0].mu * 0.1; // cm^2/g -> m^2/kg (x 0.1)
  if (energy_keV >= tbl[N - 1].E) return tbl[N - 1].mu * 0.1;

  for (size_t i = 0; i < N - 1; ++i) {
    if (energy_keV >= tbl[i].E && energy_keV <= tbl[i + 1].E) {
      // Log-log interpolation (standard for photon cross sections)
      G4double x0 = std::log(tbl[i].E), x1 = std::log(tbl[i + 1].E);
      G4double y0 = std::log(tbl[i].mu), y1 = std::log(tbl[i + 1].mu);
      G4double t = (std::log(energy_keV) - x0) / (x1 - x0);
      return std::exp(y0 + t * (y1 - y0)) * 0.1; // m^2/kg
    }
  }
  return 0.00294;
}

// ICRP Publication 74 conversion coefficient H*(10)/K_air [Sv/Gy]
inline G4double GetHstar10OverKair(G4double energy_keV) {
  struct Point { G4double E; G4double c; };
  static const Point tbl[] = {
    {  10.0, 0.008 },
    {  15.0, 0.260 },
    {  20.0, 0.610 },
    {  30.0, 1.100 },
    {  40.0, 1.470 },
    {  50.0, 1.670 },
    {  60.0, 1.740 },
    {  80.0, 1.720 },
    { 100.0, 1.650 },
    { 150.0, 1.490 },
    { 200.0, 1.400 },
    { 300.0, 1.310 },
    { 400.0, 1.260 },
    { 500.0, 1.230 },
    { 600.0, 1.210 },
    { 800.0, 1.190 },
    {1000.0, 1.170 }
  };
  constexpr size_t N = sizeof(tbl) / sizeof(tbl[0]);
  if (energy_keV <= tbl[0].E) return tbl[0].c;
  if (energy_keV >= tbl[N - 1].E) return tbl[N - 1].c;
  for (size_t i = 0; i < N - 1; ++i) {
    if (energy_keV >= tbl[i].E && energy_keV <= tbl[i + 1].E) {
      G4double t = (energy_keV - tbl[i].E) / (tbl[i + 1].E - tbl[i].E);
      return tbl[i].c + t * (tbl[i + 1].c - tbl[i].c);
    }
  }
  return 1.25;
}

// ICRP Publication 74 / 116 Effective Dose per Air Kerma E_ISO/K_air [Sv/Gy] (isotropic field)
inline G4double GetEisoOverKair(G4double energy_keV) {
  struct Point { G4double E; G4double c; };
  static const Point tbl[] = {
    {  10.0, 0.003 },
    {  15.0, 0.016 },
    {  20.0, 0.045 },
    {  30.0, 0.140 },
    {  40.0, 0.270 },
    {  50.0, 0.400 },
    {  60.0, 0.495 },
    {  80.0, 0.600 },
    { 100.0, 0.640 },
    { 150.0, 0.675 },
    { 200.0, 0.700 },
    { 300.0, 0.740 },
    { 400.0, 0.775 },
    { 500.0, 0.800 },
    { 600.0, 0.820 },
    { 800.0, 0.855 },
    {1000.0, 0.880 }
  };
  constexpr size_t N = sizeof(tbl) / sizeof(tbl[0]);
  if (energy_keV <= tbl[0].E) return tbl[0].c;
  if (energy_keV >= tbl[N - 1].E) return tbl[N - 1].c;
  for (size_t i = 0; i < N - 1; ++i) {
    if (energy_keV >= tbl[i].E && energy_keV <= tbl[i + 1].E) {
      G4double t = (energy_keV - tbl[i].E) / (tbl[i + 1].E - tbl[i].E);
      return tbl[i].c + t * (tbl[i + 1].c - tbl[i].c);
    }
  }
  return 0.76;
}

// Analytical theoretical K-gamma (delta = 20 keV) directly from the loaded spectrum
inline G4double ComputeAnalyticalKgamma_uGy_m2_MBq_h(G4double delta_keV = 20.0) {
  G4double K_1decay = 0.0; // Gy / decay at 1 m
  constexpr G4double MeV_to_J = 1.602176634e-13;
  constexpr G4double inv4pi = 1.0 / (4.0 * 3.14159265358979323846);
  for (const auto& l : GetSpectrum()) {
    if (l.energy_keV < delta_keV) continue;
    G4double E_MeV = l.energy_keV * 1e-3;
    G4double mu_en = GetAirMuEnOverRho_m2PerKg(l.energy_keV);
    K_1decay += l.yieldPerDecay * E_MeV * MeV_to_J * inv4pi * mu_en;
  }
  return K_1decay * 3.6e15; // uGy*m^2 / (MBq*h)
}

inline G4double ComputeAnalyticalHstar10_uSv_m2_MBq_h(G4double delta_keV = 20.0) {
  G4double H_1decay = 0.0;
  constexpr G4double MeV_to_J = 1.602176634e-13;
  constexpr G4double inv4pi = 1.0 / (4.0 * 3.14159265358979323846);
  for (const auto& l : GetSpectrum()) {
    if (l.energy_keV < delta_keV) continue;
    G4double E_MeV = l.energy_keV * 1e-3;
    G4double mu_en = GetAirMuEnOverRho_m2PerKg(l.energy_keV);
    G4double conv = GetHstar10OverKair(l.energy_keV);
    H_1decay += l.yieldPerDecay * E_MeV * MeV_to_J * inv4pi * mu_en * conv;
  }
  return H_1decay * 3.6e15; // uSv*m^2 / (MBq*h)
}

// Generic log-log interpolation helper for NIST XCOM mu_en/rho tables (cm^2/g -> m^2/kg)
struct MuEnPoint { G4double E; G4double mu; };

inline G4double InterpMuEn_m2PerKg(G4double energy_keV, const MuEnPoint* tbl, size_t N) {
  if (energy_keV <= tbl[0].E) return tbl[0].mu * 0.1;
  if (energy_keV >= tbl[N - 1].E) return tbl[N - 1].mu * 0.1;
  for (size_t i = 0; i < N - 1; ++i) {
    if (energy_keV >= tbl[i].E && energy_keV <= tbl[i + 1].E) {
      G4double x0 = std::log(tbl[i].E), x1 = std::log(tbl[i + 1].E);
      G4double y0 = std::log(tbl[i].mu), y1 = std::log(tbl[i + 1].mu);
      G4double t = (std::log(energy_keV) - x0) / (x1 - x0);
      return std::exp(y0 + t * (y1 - y0)) * 0.1;
    }
  }
  return tbl[N - 1].mu * 0.1;
}

// NIST XCOM mass energy-absorption coefficient (mu_en/rho) [m^2/kg] by ICRP 103 organ group
// Used for unbiased Track-Length Kerma Estimator (TLE) verification alongside Analog Edep
inline G4double GetOrganMuEnOverRho_m2PerKg(G4int organID, G4double energy_keV) {
  // ICRU-44 Soft Tissue (matches G4_TISSUE_SOFT_ICRP, Muscle, Lung, Brain, Skin, Spongiosa)
  static const MuEnPoint tblSoft[] = {
    {  10.0, 4.94400 }, {  15.0, 1.37400 }, {  20.0, 0.54400 }, {  30.0, 0.15370 },
    {  40.0, 0.06771 }, {  50.0, 0.04098 }, {  60.0, 0.03122 }, {  80.0, 0.02556 },
    { 100.0, 0.02522 }, { 150.0, 0.02739 }, { 200.0, 0.02942 }, { 300.0, 0.03160 },
    { 400.0, 0.03246 }, { 500.0, 0.03266 }, { 600.0, 0.03253 }, { 800.0, 0.03175 },
    {1000.0, 0.03072 }
  };
  // ICRU-44 Adipose Tissue (kBreast = 5)
  static const MuEnPoint tblAdipose[] = {
    {  10.0, 3.16400 }, {  15.0, 0.87940 }, {  20.0, 0.35470 }, {  30.0, 0.10660 },
    {  40.0, 0.05212 }, {  50.0, 0.03542 }, {  60.0, 0.02914 }, {  80.0, 0.02546 },
    { 100.0, 0.02556 }, { 150.0, 0.02788 }, { 200.0, 0.02993 }, { 300.0, 0.03212 },
    { 400.0, 0.03299 }, { 500.0, 0.03320 }, { 600.0, 0.03307 }, { 800.0, 0.03227 },
    {1000.0, 0.03123 }
  };
  // Liquid Water (kBladder = 7)
  static const MuEnPoint tblWater[] = {
    {  10.0, 4.94400 }, {  15.0, 1.37400 }, {  20.0, 0.55030 }, {  30.0, 0.15570 },
    {  40.0, 0.06947 }, {  50.0, 0.04223 }, {  60.0, 0.03190 }, {  80.0, 0.02597 },
    { 100.0, 0.02546 }, { 150.0, 0.02764 }, { 200.0, 0.02967 }, { 300.0, 0.03192 },
    { 400.0, 0.03279 }, { 500.0, 0.03299 }, { 600.0, 0.03284 }, { 800.0, 0.03206 },
    {1000.0, 0.03103 }
  };
  // ICRU Compact Bone (kBoneSurface = 11)
  static const MuEnPoint tblBone[] = {
    {  10.0, 19.6300 }, {  15.0, 6.08500 }, {  20.0, 2.57000 }, {  30.0, 0.74780 },
    {  40.0, 0.30810 }, {  50.0, 0.15660 }, {  60.0, 0.09427 }, {  80.0, 0.04884 },
    { 100.0, 0.03566 }, { 150.0, 0.02923 }, { 200.0, 0.02944 }, { 300.0, 0.03073 },
    { 400.0, 0.03133 }, { 500.0, 0.03144 }, { 600.0, 0.03127 }, { 800.0, 0.03049 },
    {1000.0, 0.02949 }
  };

  if (organID == 5)  return InterpMuEn_m2PerKg(energy_keV, tblAdipose, sizeof(tblAdipose)/sizeof(tblAdipose[0]));
  if (organID == 7)  return InterpMuEn_m2PerKg(energy_keV, tblWater,   sizeof(tblWater)/sizeof(tblWater[0]));
  if (organID == 11) return InterpMuEn_m2PerKg(energy_keV, tblBone,    sizeof(tblBone)/sizeof(tblBone[0]));
  return InterpMuEn_m2PerKg(energy_keV, tblSoft, sizeof(tblSoft)/sizeof(tblSoft[0]));
}

} // namespace I131Data

#endif
