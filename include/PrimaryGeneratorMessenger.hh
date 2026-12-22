#ifndef PRIMARYGENERATORMESSENGER_HH
#define PRIMARYGENERATORMESSENGER_HH

#include "G4UImessenger.hh"
#include "globals.hh"

class G4UIdirectory;
class G4UIcmdWithADouble;

class PrimaryGeneratorMessenger : public G4UImessenger {
public:
  PrimaryGeneratorMessenger();
  ~PrimaryGeneratorMessenger() override;

  void SetNewValue(G4UIcommand* command, G4String newValue) override;

private:
  G4UIdirectory*      fSourceDir;
  G4UIcmdWithADouble* fThyroidCmd;
  G4UIcmdWithADouble* fBladderCmd;
  G4UIcmdWithADouble* fStomachCmd;
  G4UIcmdWithADouble* fSalivaryCmd;
  G4UIcmdWithADouble* fWholeBodyCmd;
};

#endif
