#ifndef ICRP103ORGANS_HH
#define ICRP103ORGANS_HH

#include "G4Types.hh"
#include <string>
#include <vector>

namespace ICRP103 {

// Canonical ICRP 103 organ/tissue groups used for Effective Dose E = sum(w_T * H_T)
enum OrganID : G4int {
  kAir           = 0,
  kBoneMarrow    = 1,  // w_T = 0.12 (Red bone marrow / active marrow)
  kColon         = 2,  // w_T = 0.12
  kLung          = 3,  // w_T = 0.12
  kStomach       = 4,  // w_T = 0.12
  kBreast        = 5,  // w_T = 0.12
  kGonads        = 6,  // w_T = 0.08
  kBladder       = 7,  // w_T = 0.04
  kEsophagus     = 8,  // w_T = 0.04
  kLiver         = 9,  // w_T = 0.04
  kThyroid       = 10, // w_T = 0.04
  kBoneSurface   = 11, // w_T = 0.01 (Cortical bone / skeleton surface)
  kBrain         = 12, // w_T = 0.01
  kSalivary      = 13, // w_T = 0.01
  kSkin          = 14, // w_T = 0.01
  kRemainder     = 15, // w_T = 0.12 (Adrenals, ET, Gallbladder, Heart, Kidneys, Lymph, Muscle, Oral, Pancreas, Prostate/Uterus, Small intestine, Spleen, Thymus)
  kNumOrgans     = 16
};

struct OrganInfo {
  OrganID id;
  const char* name;
  G4double wT; // ICRP 103 tissue weighting factor
};

inline const std::vector<OrganInfo>& GetOrganTable() {
  static const std::vector<OrganInfo> table = {
    { kAir,         "Air",            0.00 },
    { kBoneMarrow,  "RedBoneMarrow",  0.12 },
    { kColon,       "Colon",          0.12 },
    { kLung,        "Lungs",          0.12 },
    { kStomach,     "Stomach",        0.12 },
    { kBreast,      "Breasts",        0.12 },
    { kGonads,      "Gonads",         0.08 },
    { kBladder,     "Bladder",        0.04 },
    { kEsophagus,   "Esophagus",      0.04 },
    { kLiver,       "Liver",          0.04 },
    { kThyroid,     "Thyroid",        0.04 },
    { kBoneSurface, "BoneSurface",    0.01 },
    { kBrain,       "Brain",          0.01 },
    { kSalivary,    "SalivaryGlands", 0.01 },
    { kSkin,        "Skin",           0.01 },
    { kRemainder,   "Remainder",      0.12 }
  };
  return table;
}

// Map official Geant4 ICRP110_HumanPhantoms material index (0..52) -> ICRP 103 OrganID
// Ordering matches ICRP110PhantomConstruction.cc (Geant4 11.4):
//  0: Air, 1: teeth, 2: bone(cortical), 3..25: spongiosa/marrow bones, 26: cartilage,
//  27: skin, 28: blood, 29: muscle, 30: liver, 31: pancreas, 32: brain, 33: heart,
//  34: eye, 35: kidney, 36: stomach, 37: intestine_sml, 38: intestine_lrg(colon),
//  39: spleen, 40: thyroid, 41: bladder, 42: ovaries_testes, 43: adrenals,
//  44: oesophagus, 45: misc(salivary/soft), 46: uterus_prostate, 47: lymph,
//  48: breast_glandular, 49: breast_adipose, 50: lung, 51: gastro_content, 52: urine
inline OrganID MapICRP110MatIDToOrgan(G4int matID) {
  if (matID <= 0) return kAir;
  if (matID == 1 || matID == 2 || matID == 26) return kBoneSurface;
  if (matID >= 3 && matID <= 25) return kBoneMarrow; // Spongiosa regions (active marrow)
  switch (matID) {
    case 27: return kSkin;
    case 30: return kLiver;
    case 32: return kBrain;
    case 36: return kStomach;
    case 38: return kColon;
    case 40: return kThyroid;
    case 41: return kBladder;
    case 42: return kGonads;
    case 44: return kEsophagus;
    case 45: return kSalivary; // Misc head/salivary/soft
    case 48:
    case 49: return kBreast;
    case 50: return kLung;
    case 51: return kStomach;
    case 52: return kBladder;
    default: return kRemainder; // blood, muscle, pancreas, heart, eye, kidney, small int, spleen, adrenals, uterus/prostate, lymph
  }
}

} // namespace ICRP103

#endif
