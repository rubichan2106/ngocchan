#include "PhysicsList.hh"

#include "G4EmStandardPhysics_option4.hh"
#include "G4EmParameters.hh"
#include "G4RegionStore.hh"
#include "G4Region.hh"
#include "G4ProductionCuts.hh"
#include "G4SystemOfUnits.hh"

PhysicsList::PhysicsList() : G4VModularPhysicsList() {
  SetVerboseLevel(0);
  // High-accuracy EM physics for 10 keV - 1 MeV photon/electron transport
  // (accurate Compton, Rayleigh, photoelectric, and atomic de-excitation)
  RegisterPhysics(new G4EmStandardPhysics_option4(0));

  auto* emParams = G4EmParameters::Instance();
  emParams->SetFluo(true);
  emParams->SetAuger(false);
  emParams->SetPixe(false);
}

void PhysicsList::SetCuts() {
  // Coarse electron cut in concrete walls & source volume (5 mm > max 535 keV e- range)
  // gives 5x-8x speedup with zero loss of photon transport accuracy
  SetCutValue(0.5 * mm, "gamma");
  SetCutValue(5.0 * mm, "e-");
  SetCutValue(5.0 * mm, "e+");

  // Fine production cuts (0.1 mm) inside Target Phantom & K-gamma CPE Scoring Region
  auto* reg = G4RegionStore::GetInstance()->GetRegion("ScoringRegion", false);
  if (reg) {
    auto* cuts = new G4ProductionCuts();
    cuts->SetProductionCut(0.1 * mm, "gamma");
    cuts->SetProductionCut(0.1 * mm, "e-");
    cuts->SetProductionCut(0.1 * mm, "e+");
    reg->SetProductionCuts(cuts);
  }
}
