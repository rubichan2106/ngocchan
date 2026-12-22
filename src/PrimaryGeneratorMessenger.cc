#include "PrimaryGeneratorMessenger.hh"
#include "PrimaryGeneratorAction.hh"

#include "G4UIdirectory.hh"
#include "G4UIcmdWithADouble.hh"

PrimaryGeneratorMessenger::PrimaryGeneratorMessenger() {
  fSourceDir = new G4UIdirectory("/source/");
  fSourceDir->SetGuidance("Organ-weighted I-131 activity distribution inside source patient.");

  fThyroidCmd = new G4UIcmdWithADouble("/source/thyroidWeight", this);
  fThyroidCmd->SetGuidance("Activity fraction in thyroid / thyroid remnant (default 0.15 for DTC)");
  fThyroidCmd->SetParameterName("w", false);

  fBladderCmd = new G4UIcmdWithADouble("/source/bladderWeight", this);
  fBladderCmd->SetGuidance("Activity fraction in urinary bladder (default 0.15)");
  fBladderCmd->SetParameterName("w", false);

  fStomachCmd = new G4UIcmdWithADouble("/source/stomachWeight", this);
  fStomachCmd->SetGuidance("Activity fraction in stomach / GI tract (default 0.05)");
  fStomachCmd->SetParameterName("w", false);

  fSalivaryCmd = new G4UIcmdWithADouble("/source/salivaryWeight", this);
  fSalivaryCmd->SetGuidance("Activity fraction in salivary glands (default 0.05)");
  fSalivaryCmd->SetParameterName("w", false);

  fWholeBodyCmd = new G4UIcmdWithADouble("/source/wholeBodyWeight", this);
  fWholeBodyCmd->SetGuidance("Activity fraction distributed in whole-body remainder (default 0.60)");
  fWholeBodyCmd->SetParameterName("w", false);
}

PrimaryGeneratorMessenger::~PrimaryGeneratorMessenger() {
  delete fWholeBodyCmd;
  delete fSalivaryCmd;
  delete fStomachCmd;
  delete fBladderCmd;
  delete fThyroidCmd;
  delete fSourceDir;
}

void PrimaryGeneratorMessenger::SetNewValue(G4UIcommand* command, G4String newValue) {
  if (command == fThyroidCmd)        SourceOrganWeights::thyroid.store(fThyroidCmd->GetNewDoubleValue(newValue));
  else if (command == fBladderCmd)   SourceOrganWeights::bladder.store(fBladderCmd->GetNewDoubleValue(newValue));
  else if (command == fStomachCmd)   SourceOrganWeights::stomach.store(fStomachCmd->GetNewDoubleValue(newValue));
  else if (command == fSalivaryCmd)  SourceOrganWeights::salivary.store(fSalivaryCmd->GetNewDoubleValue(newValue));
  else if (command == fWholeBodyCmd) SourceOrganWeights::wholeBody.store(fWholeBodyCmd->GetNewDoubleValue(newValue));
}
