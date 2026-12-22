#include "SteppingAction.hh"
#include "DetectorConstruction.hh"
#include "EventAction.hh"
#include "I131Spectrum.hh"

#include "G4Step.hh"
#include "G4Track.hh"
#include "G4Gamma.hh"
#include "G4Material.hh"
#include "G4SystemOfUnits.hh"
#include "G4VTouchable.hh"

SteppingAction::SteppingAction(const DetectorConstruction* det, EventAction* evAct)
  : fDetector(det), fEventAction(evAct)
{}

void SteppingAction::UserSteppingAction(const G4Step* step) {
  const auto* preStep = step->GetPreStepPoint();
  const auto* touch   = preStep->GetTouchable();
  if (!touch || !touch->GetVolume()) return;

  const auto* preLV = touch->GetVolume()->GetLogicalVolume();

  // Mode 1: K-gamma verification
  if (fDetector->GetSimMode() == "kgamma") {
    if (preLV == fDetector->GetKGammaFluenceSphereLV() &&
        preStep->GetStepStatus() == fGeomBoundary &&
        step->GetTrack()->GetParentID() == 0 &&
        step->GetTrack()->GetCurrentStepNumber() <= 2 &&
        step->GetTrack()->GetDefinition() == G4Gamma::GammaDefinition()) {
      const G4ThreeVector& pos = preStep->GetPosition();
      const G4ThreeVector& dir = preStep->GetMomentumDirection();
      if (pos.dot(dir) > 0.0) {
        G4double E_keV = preStep->GetKineticEnergy() / keV;
        if (E_keV >= 20.0) {
          constexpr G4double MeV_to_J = 1.602176634e-13;
          G4double R_m   = fDetector->GetKGammaRadiusM();
          G4double mu_en = I131Data::GetAirMuEnOverRho_m2PerKg(E_keV);
          G4double kAir  = (E_keV * 1e-3 * MeV_to_J) / (4.0 * CLHEP::pi * R_m * R_m) * mu_en;
          G4double hStar = kAir * I131Data::GetHstar10OverKair(E_keV);
          fEventAction->AddKGammaCrossing(kAir, hStar);
        }
      }
    }
    if (preLV == fDetector->GetKGammaTissueShellLV()) {
      G4double edep = step->GetTotalEnergyDeposit();
      if (edep > 0.0) {
        fEventAction->AddKGammaTissueEdepJ(edep / joule);
      }
    }
    return;
  }

  // Mode 3: Decoupled spherical air detectors (MCNP F4 track-length fluence -> K_air, H*(10), E_ISO)
  if (fDetector->GetSimMode() == "decoupled") {
    if (preLV == fDetector->GetDecoupledDetLV() &&
        step->GetTrack()->GetDefinition() == G4Gamma::GammaDefinition()) {
      const G4double stepLen = step->GetStepLength();
      if (stepLen > 0.0) {
        const G4double E_keV = preStep->GetKineticEnergy() / keV;
        if (E_keV >= 10.0) {
          constexpr G4double MeV_to_J = 1.602176634e-13;
          const G4int detID   = touch->GetCopyNumber(0);
          const G4double phi  = (stepLen / m) / fDetector->GetDecoupledDetVolM3(); // m^-2
          const G4double muEn = I131Data::GetAirMuEnOverRho_m2PerKg(E_keV);        // m^2/kg
          const G4double kAir = phi * (E_keV * 1e-3 * MeV_to_J) * muEn;            // Gy
          const G4double h10  = kAir * I131Data::GetHstar10OverKair(E_keV);        // Sv
          const G4double eIso = kAir * I131Data::GetEisoOverKair(E_keV);           // Sv
          fEventAction->AddDecoupledDetScore(detID, kAir, h10, eIso);
        }
      }
    }
    return;
  }

  // Mode 2: Isolation Room target phantom voxel scoring (G4PhantomParameterisation)
  if (preLV == fDetector->GetTargetVoxelLV()) {
    const auto* tgt = fDetector->GetTargetPhantomData();
    if (!tgt) return;

    // 1D copyNo directly indexes tgt->organIDs (unique material per organ -> SkipEqualMaterials exact!)
    const G4int copyNo = touch->GetCopyNumber(0);
    if (copyNo < 0 || static_cast<size_t>(copyNo) >= tgt->organIDs.size()) return;

    const G4int orgID = static_cast<G4int>(tgt->organIDs[static_cast<size_t>(copyNo)]);
    if (orgID <= 0) return;

    // 1) Primary score: Exact Analog Geant4 energy deposition (Edep)
    const G4double edep = step->GetTotalEnergyDeposit();
    if (edep > 0.0) {
      fEventAction->AddOrganEdepJ(orgID, edep / joule);
    }

    // 2) Secondary score: Unbiased Track-Length Kerma Estimator (TLE) for photons
    //    Dramatically lowers variance in tiny organs (Breasts 25 g, Thyroid 20 g, Gonads 35 g)
    if (step->GetTrack()->GetDefinition() == G4Gamma::GammaDefinition()) {
      const G4double stepLen = step->GetStepLength();
      if (stepLen > 0.0) {
        const G4double E_keV = preStep->GetKineticEnergy() / keV;
        if (E_keV > 1.0) {
          constexpr G4double MeV_to_J = 1.602176634e-13;
          const G4double L_m         = stepLen / m;
          const G4double rho_kg_m3   = preStep->GetMaterial()->GetDensity() / (kg / m3);
          const G4double muEn_m2_kg  = I131Data::GetOrganMuEnOverRho_m2PerKg(orgID, E_keV);
          const G4double kermaE_J    = L_m * rho_kg_m3 * muEn_m2_kg * (E_keV * 1e-3 * MeV_to_J);
          fEventAction->AddOrganTleJ(orgID, kermaE_J);
        }
      }
    }
  }
}
