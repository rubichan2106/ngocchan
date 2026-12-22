#include "StackingAction.hh"
#include "DetectorConstruction.hh"

#include "G4Track.hh"
#include "G4Electron.hh"
#include "G4Positron.hh"

StackingAction::StackingAction(const DetectorConstruction* det)
  : fDetector(det)
{}

G4ClassificationOfNewTrack StackingAction::ClassifyNewTrack(const G4Track* track) {
  const G4String& mode = fDetector->GetSimMode();
  if (mode == "kgamma") {
    return fUrgent;
  }

  const auto* def = track->GetDefinition();
  if (def == G4Electron::ElectronDefinition() || def == G4Positron::PositronDefinition()) {
    // In decoupled mode, detectors use exact photon track-length fluence -> electrons not needed
    if (mode == "decoupled") {
      return fKill;
    }
    const G4ThreeVector& pos = track->GetPosition();
    const G4ThreeVector& bMin = fDetector->GetTargetBBoxMin();
    const G4ThreeVector& bMax = fDetector->GetTargetBBoxMax();
    if (pos.x() < bMin.x() || pos.x() > bMax.x() ||
        pos.y() < bMin.y() || pos.y() > bMax.y() ||
        pos.z() < bMin.z() || pos.z() > bMax.z()) {
      return fKill;
    }
  }

  return fUrgent;
}
