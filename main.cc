#include "DetectorConstruction.hh"
#include "PhysicsList.hh"
#include "ActionInitialization.hh"
#include "PrimaryGeneratorMessenger.hh"

#include "G4RunManagerFactory.hh"
#include "G4UImanager.hh"
#include "G4VisExecutive.hh"
#include "G4UIExecutive.hh"
#include "Randomize.hh"

#include <ctime>
#include <memory>

int main(int argc, char** argv) {
  // Interactive UI only if no macro argument is passed
  G4UIExecutive* ui = nullptr;
  if (argc == 1) {
    ui = new G4UIExecutive(argc, argv);
  }

  // Reproducible-yet-distinct seed (can be overridden in macro with /random/setSeeds)
  G4Random::setTheEngine(new CLHEP::MTwistEngine);
  G4Random::setTheSeed(20261218);

  auto runManager = std::unique_ptr<G4RunManager>(
      G4RunManagerFactory::CreateRunManager(G4RunManagerType::Default));

  auto* detector = new DetectorConstruction();
  runManager->SetUserInitialization(detector);
  runManager->SetUserInitialization(new PhysicsList());
  runManager->SetUserInitialization(new ActionInitialization(detector));

  // Register organ-weighted source messenger on master thread
  PrimaryGeneratorMessenger sourceMessenger;

  auto* visManager = new G4VisExecutive("Quiet");
  visManager->Initialize();

  auto* UImanager = G4UImanager::GetUIpointer();

  if (!ui) {
    // Batch mode: execute user macro
    G4String command = "/control/execute ";
    G4String fileName = argv[1];
    UImanager->ApplyCommand(command + fileName);
  } else {
    // Interactive visualization mode: load 3D isolation room view
    UImanager->ApplyCommand("/control/execute macros/vis.mac");
    ui->SessionStart();
    delete ui;
  }

  delete visManager;
  return 0;
}
