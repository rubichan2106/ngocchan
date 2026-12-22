#ifndef EVENTACTION_HH
#define EVENTACTION_HH

#include "ICRP103Organs.hh"
#include "G4UserEventAction.hh"
#include "G4Types.hh"

#include <array>

class DetectorConstruction;

class EventAction : public G4UserEventAction {
public:
  explicit EventAction(const DetectorConstruction* det);
  ~EventAction() override = default;

  void BeginOfEventAction(const G4Event* event) override;
  void EndOfEventAction(const G4Event* event) override;

  void AddOrganEdepJ(G4int organID, G4double edep_J) {
    if (organID > 0 && organID < ICRP103::kNumOrgans) {
      fOrganEdepJ[organID] += edep_J;
      fHasOrganHit = true;
    }
  }

  void AddOrganTleJ(G4int organID, G4double kermaE_J) {
    if (organID > 0 && organID < ICRP103::kNumOrgans) {
      fOrganTleJ[organID] += kermaE_J;
      fHasTleHit = true;
    }
  }

  void AddKGammaCrossing(G4double kAir, G4double hStar) {
    fEvKAir  += kAir;
    fEvHStar += hStar;
  }

  void AddKGammaTissueEdepJ(G4double edep_J) {
    fEvTissueEdepJ += edep_J;
  }

  void AddDecoupledDetScore(G4int detID, G4double kAir, G4double hStar10, G4double eIso) {
    if (detID >= 0 && detID < 6) {
      fDetKAir[detID]  += kAir;
      fDetHStar[detID] += hStar10;
      fDetEIso[detID]  += eIso;
      fHasDetHit = true;
    }
  }

private:
  const DetectorConstruction* fDetector;
  std::array<G4double, ICRP103::kNumOrgans> fOrganEdepJ{};
  std::array<G4double, ICRP103::kNumOrgans> fOrganTleJ{};
  G4bool   fHasOrganHit   = false;
  G4bool   fHasTleHit     = false;
  G4double fEvKAir        = 0.0;
  G4double fEvHStar       = 0.0;
  G4double fEvTissueEdepJ = 0.0;
  std::array<G4double, 6> fDetKAir{};
  std::array<G4double, 6> fDetHStar{};
  std::array<G4double, 6> fDetEIso{};
  G4bool   fHasDetHit     = false;
};

#endif
