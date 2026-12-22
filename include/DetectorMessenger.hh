#ifndef DETECTORMESSENGER_HH
#define DETECTORMESSENGER_HH

#include "G4UImessenger.hh"
#include "globals.hh"

class DetectorConstruction;
class G4UIdirectory;
class G4UIcmdWithAString;
class G4UIcmdWithADouble;

class DetectorMessenger : public G4UImessenger {
public:
  explicit DetectorMessenger(DetectorConstruction* det);
  ~DetectorMessenger() override;

  void SetNewValue(G4UIcommand* command, G4String newValue) override;

private:
  DetectorConstruction* fDetector;

  G4UIdirectory*      fSimDir;
  G4UIdirectory*      fRoomDir;
  G4UIdirectory*      fPhantomDir;

  G4UIcmdWithAString* fSimModeCmd;
  G4UIcmdWithAString* fConfigNameCmd;

  G4UIcmdWithAString* fPhantomModeCmd;
  G4UIcmdWithAString* fPhantomSexCmd;
  G4UIcmdWithAString* fICRPDataDirCmd;

  G4UIcmdWithADouble* fConcreteRhoCmd;
  G4UIcmdWithAString* fSourcePatientCmd;
  G4UIcmdWithAString* fPosACmd;
  G4UIcmdWithAString* fPosBCmd;
};

#endif
