#include "ActionInitialization.hh"
#include "DetectorConstruction.hh"
#include "PrimaryGeneratorAction.hh"
#include "RunAction.hh"
#include "EventAction.hh"
#include "SteppingAction.hh"
#include "StackingAction.hh"

ActionInitialization::ActionInitialization(const DetectorConstruction* det)
  : fDetector(det)
{}

void ActionInitialization::BuildForMaster() const {
  SetUserAction(new RunAction(fDetector));
}

void ActionInitialization::Build() const {
  SetUserAction(new PrimaryGeneratorAction(fDetector));
  SetUserAction(new RunAction(fDetector));
  auto* evAct = new EventAction(fDetector);
  SetUserAction(evAct);
  SetUserAction(new SteppingAction(fDetector, evAct));
  SetUserAction(new StackingAction(fDetector));
}
