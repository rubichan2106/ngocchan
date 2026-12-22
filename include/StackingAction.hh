#ifndef STACKINGACTION_HH
#define STACKINGACTION_HH

#include "G4UserStackingAction.hh"
#include "G4ClassificationOfNewTrack.hh"

class DetectorConstruction;
class G4Track;

// Kills secondary electrons/positrons born strictly outside Target Phantom AABB (+50 mm CPE margin)
// in room mode (max e- range in concrete/tissue at I-131 energies is < 2 mm; bremsstrahlung < 0.1%).
// All photons (primary, Compton, Rayleigh, X-ray fluorescence) and all K-gamma tracks are untouched.
class StackingAction : public G4UserStackingAction {
public:
  explicit StackingAction(const DetectorConstruction* det);
  ~StackingAction() override = default;

  G4ClassificationOfNewTrack ClassifyNewTrack(const G4Track* track) override;

private:
  const DetectorConstruction* fDetector;
};

#endif
