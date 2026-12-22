#ifndef RUNACTION_HH
#define RUNACTION_HH

#include "G4UserRunAction.hh"
#include "globals.hh"

class DetectorConstruction;
class G4Run;
class SimRun;

class RunAction : public G4UserRunAction {
public:
  explicit RunAction(const DetectorConstruction* det);
  ~RunAction() override = default;

  G4Run* GenerateRun() override;
  void BeginOfRunAction(const G4Run* run) override;
  void EndOfRunAction(const G4Run* run) override;

private:
  void ReportKGammaResults(const SimRun* run, G4long nEvents) const;
  void ReportRoomResults(const SimRun* run, G4long nEvents) const;
  void ReportDecoupledResults(const SimRun* run, G4long nEvents) const;

  const DetectorConstruction* fDetector;
};

#endif
