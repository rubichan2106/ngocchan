#ifndef PRIMARYGENERATORACTION_HH
#define PRIMARYGENERATORACTION_HH

#include "G4VUserPrimaryGeneratorAction.hh"
#include "G4Types.hh"

#include <atomic>

class G4ParticleGun;
class G4Event;
class DetectorConstruction;
class PrimaryGeneratorMessenger;

// Shared thread-safe organ source weights (configured via /source/ macro commands)
struct SourceOrganWeights {
  static std::atomic<G4double> thyroid;
  static std::atomic<G4double> bladder;
  static std::atomic<G4double> stomach;
  static std::atomic<G4double> salivary;
  static std::atomic<G4double> wholeBody;
};

class PrimaryGeneratorAction : public G4VUserPrimaryGeneratorAction {
public:
  explicit PrimaryGeneratorAction(const DetectorConstruction* det);
  ~PrimaryGeneratorAction() override;

  void GeneratePrimaries(G4Event* event) override;

private:
  const DetectorConstruction* fDetector;
  G4ParticleGun* fGun;
};

#endif
