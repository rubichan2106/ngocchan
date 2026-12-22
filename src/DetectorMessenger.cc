#include "DetectorMessenger.hh"
#include "DetectorConstruction.hh"

#include "G4UIdirectory.hh"
#include "G4UIcmdWithAString.hh"
#include "G4UIcmdWithADouble.hh"

DetectorMessenger::DetectorMessenger(DetectorConstruction* det)
  : fDetector(det)
{
  fSimDir = new G4UIdirectory("/sim/");
  fSimDir->SetGuidance("Simulation mode and output control.");

  fSimModeCmd = new G4UIcmdWithAString("/sim/mode", this);
  fSimModeCmd->SetGuidance("Select simulation mode: kgamma, room, or decoupled");
  fSimModeCmd->SetParameterName("mode", false);
  fSimModeCmd->SetCandidates("kgamma room decoupled");

  fConfigNameCmd = new G4UIcmdWithAString("/sim/configName", this);
  fConfigNameCmd->SetGuidance("Label for current configuration output files");
  fConfigNameCmd->SetParameterName("name", false);

  fPhantomDir = new G4UIdirectory("/phantom/");
  fPhantomDir->SetGuidance("Voxel phantom settings (ICRP110 or BuiltinVoxel).");

  fPhantomModeCmd = new G4UIcmdWithAString("/phantom/mode", this);
  fPhantomModeCmd->SetGuidance("Phantom type: ICRP110 (auto-fallback to BuiltinVoxel if data missing) or BuiltinVoxel");
  fPhantomModeCmd->SetParameterName("mode", false);
  fPhantomModeCmd->SetCandidates("ICRP110 BuiltinVoxel");

  fPhantomSexCmd = new G4UIcmdWithAString("/phantom/sex", this);
  fPhantomSexCmd->SetGuidance("Phantom sex: male or female");
  fPhantomSexCmd->SetParameterName("sex", false);
  fPhantomSexCmd->SetCandidates("male female");

  fICRPDataDirCmd = new G4UIcmdWithAString("/phantom/icrpDataDir", this);
  fICRPDataDirCmd->SetGuidance("Path to official ICRPdata directory");
  fICRPDataDirCmd->SetParameterName("dir", false);

  fRoomDir = new G4UIdirectory("/room/");
  fRoomDir->SetGuidance("Isolation room geometry and patient placement.");

  fConcreteRhoCmd = new G4UIcmdWithADouble("/room/concreteDensity", this);
  fConcreteRhoCmd->SetGuidance("Concrete density in g/cm3 (default 2.30, NCRP standard 2.35)");
  fConcreteRhoCmd->SetParameterName("rho", false);

  fSourcePatientCmd = new G4UIcmdWithAString("/room/sourcePatient", this);
  fSourcePatientCmd->SetGuidance("Which patient emits I-131: A or B");
  fSourcePatientCmd->SetParameterName("who", false);
  fSourcePatientCmd->SetCandidates("A B");

  fPosACmd = new G4UIcmdWithAString("/room/patientA", this);
  fPosACmd->SetGuidance("Location of Patient A");
  fPosACmd->SetParameterName("pos", false);
  fPosACmd->SetCandidates("bed sofa wc sink corridorA corridorB");

  fPosBCmd = new G4UIcmdWithAString("/room/patientB", this);
  fPosBCmd->SetGuidance("Location of Patient B");
  fPosBCmd->SetParameterName("pos", false);
  fPosBCmd->SetCandidates("bed sofa wc sink corridorA corridorB");
}

DetectorMessenger::~DetectorMessenger() {
  delete fPosBCmd;
  delete fPosACmd;
  delete fSourcePatientCmd;
  delete fConcreteRhoCmd;
  delete fICRPDataDirCmd;
  delete fPhantomSexCmd;
  delete fPhantomModeCmd;
  delete fConfigNameCmd;
  delete fSimModeCmd;
  delete fRoomDir;
  delete fPhantomDir;
  delete fSimDir;
}

void DetectorMessenger::SetNewValue(G4UIcommand* command, G4String newValue) {
  if (command == fSimModeCmd)           fDetector->SetSimMode(newValue);
  else if (command == fConfigNameCmd)   fDetector->SetConfigName(newValue);
  else if (command == fPhantomModeCmd)  fDetector->SetPhantomMode(newValue);
  else if (command == fPhantomSexCmd)   fDetector->SetPhantomSex(newValue);
  else if (command == fICRPDataDirCmd)  fDetector->SetICRPDataDir(newValue);
  else if (command == fConcreteRhoCmd)  fDetector->SetConcreteDensity(fConcreteRhoCmd->GetNewDoubleValue(newValue));
  else if (command == fSourcePatientCmd) fDetector->SetSourcePatient(newValue);
  else if (command == fPosACmd)         fDetector->SetPatientAPos(newValue);
  else if (command == fPosBCmd)         fDetector->SetPatientBPos(newValue);
}
