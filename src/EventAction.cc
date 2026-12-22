#include "EventAction.hh"
#include "DetectorConstruction.hh"
#include "SimRun.hh"

#include "G4RunManager.hh"

EventAction::EventAction(const DetectorConstruction* det)
  : fDetector(det)
{}

void EventAction::BeginOfEventAction(const G4Event*) {
  if (fHasOrganHit) {
    fOrganEdepJ.fill(0.0);
    fHasOrganHit = false;
  }
  if (fHasTleHit) {
    fOrganTleJ.fill(0.0);
    fHasTleHit = false;
  }
  if (fHasDetHit) {
    fDetKAir.fill(0.0);
    fDetHStar.fill(0.0);
    fDetEIso.fill(0.0);
    fHasDetHit = false;
  }
  fEvKAir        = 0.0;
  fEvHStar       = 0.0;
  fEvTissueEdepJ = 0.0;
}

void EventAction::EndOfEventAction(const G4Event*) {
  auto* run = static_cast<SimRun*>(G4RunManager::GetRunManager()->GetNonConstCurrentRun());
  if (!run) return;

  const G4String& mode = fDetector->GetSimMode();
  if (mode == "kgamma") {
    if (fEvKAir > 0.0 || fEvHStar > 0.0 || fEvTissueEdepJ > 0.0) {
      run->AddKGammaEvent(fEvKAir, fEvHStar, fEvTissueEdepJ);
    }
    return;
  }

  if (mode == "decoupled") {
    if (fHasDetHit) {
      run->AddDecoupledEvent(fDetKAir, fDetHStar, fDetEIso);
    }
    return;
  }

  if (fHasOrganHit || fHasTleHit) {
    const auto* tgt = fDetector->GetTargetPhantomData();
    G4double evEffEdep = 0.0;
    G4double evEffTle  = 0.0;
    if (tgt) {
      const auto& tbl = ICRP103::GetOrganTable();
      for (int i = 1; i < ICRP103::kNumOrgans; ++i) {
        G4double mKg = tgt->organMassKg[i];
        if (mKg <= 0.0) continue;
        if (fOrganEdepJ[i] > 0.0) {
          evEffEdep += tbl[i].wT * (fOrganEdepJ[i] / mKg);
        }
        if (fOrganTleJ[i] > 0.0) {
          evEffTle += tbl[i].wT * (fOrganTleJ[i] / mKg);
        }
      }
    }
    if (fHasOrganHit) {
      run->AddEventOrganEdep(fOrganEdepJ, evEffEdep);
    }
    if (fHasTleHit) {
      run->AddEventOrganTle(fOrganTleJ, evEffTle);
    }
  }
}
