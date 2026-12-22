#include "DetectorConstruction.hh"
#include "DetectorMessenger.hh"

#include "G4Box.hh"
#include "G4Sphere.hh"
#include "G4Ellipsoid.hh"
#include "G4LogicalVolume.hh"
#include "G4PVPlacement.hh"
#include "G4PVParameterised.hh"
#include "G4PhantomParameterisation.hh"
#include "G4NistManager.hh"
#include "G4SystemOfUnits.hh"
#include "G4VisAttributes.hh"
#include "G4Colour.hh"
#include "G4RunManager.hh"
#include "G4Region.hh"
#include "G4RegionStore.hh"
#include "G4ProductionCuts.hh"

#include <algorithm>
#include <cmath>
#include <limits>

DetectorConstruction::DetectorConstruction() {
  fMessenger = new DetectorMessenger(this);
}

DetectorConstruction::~DetectorConstruction() {
  delete fMessenger;
}

void DetectorConstruction::SetSimMode(const G4String& mode) {
  fSimMode = mode;
  G4RunManager::GetRunManager()->ReinitializeGeometry(true);
}
void DetectorConstruction::SetPhantomMode(const G4String& mode) {
  fPhantomMode = mode;
  G4RunManager::GetRunManager()->ReinitializeGeometry(true);
}
void DetectorConstruction::SetPhantomSex(const G4String& sex) {
  fPhantomSex = sex;
  G4RunManager::GetRunManager()->ReinitializeGeometry(true);
}
void DetectorConstruction::SetICRPDataDir(const G4String& dir) {
  fICRPDataDir = dir;
}
void DetectorConstruction::SetConcreteDensity(G4double rho) {
  fConcreteRho = rho;
  G4RunManager::GetRunManager()->ReinitializeGeometry(true);
}
void DetectorConstruction::SetSourcePatient(const G4String& who) {
  fSourcePatient = who;
  G4RunManager::GetRunManager()->ReinitializeGeometry(true);
}
void DetectorConstruction::SetPatientAPos(const G4String& pos) {
  fPosA = pos;
  G4RunManager::GetRunManager()->ReinitializeGeometry(true);
}
void DetectorConstruction::SetPatientBPos(const G4String& pos) {
  fPosB = pos;
  G4RunManager::GetRunManager()->ReinitializeGeometry(true);
}
void DetectorConstruction::SetConfigName(const G4String& name) {
  fConfigName = name;
}

G4VPhysicalVolume* DetectorConstruction::Construct() {
  fTargetVoxelLV      = nullptr;
  fKGammaSphereLV     = nullptr;
  fKGammaTissueCoreLV = nullptr;
  fDecoupledDetLV     = nullptr;

  if (fSimMode == "kgamma") {
    return ConstructKGammaBenchmark();
  }
  if (fSimMode == "decoupled") {
    return ConstructDecoupledRoom();
  }
  return ConstructIsolationRoom();
}

// ============================================================================
// MODE 1: Built-in K-gamma (Specific Gamma-Ray Constant) Verification Geometry
// ============================================================================
G4VPhysicalVolume* DetectorConstruction::ConstructKGammaBenchmark() {
  auto* nist = G4NistManager::Instance();
  auto* matVacuum = nist->FindOrBuildMaterial("G4_Galactic");
  auto* matTissue = nist->FindOrBuildMaterial("G4_TISSUE_SOFT_ICRP");
  fMatAir = nist->FindOrBuildMaterial("G4_AIR");

  auto* solidWorld = new G4Box("KGammaWorld", 2.0 * m, 2.0 * m, 2.0 * m);
  auto* logicWorld = new G4LogicalVolume(solidWorld, matVacuum, "KGammaWorld");
  logicWorld->SetVisAttributes(G4VisAttributes::GetInvisible());
  auto* physWorld = new G4PVPlacement(nullptr, G4ThreeVector(), logicWorld,
                                      "KGammaWorld", nullptr, false, 0, true);

  // Method 1: Virtual vacuum spherical shell at R = 1.000 m for exact fluence -> Gamma_delta & H*(10)
  fKGammaRadiusM = 1.0;
  auto* solidFluenceSphere = new G4Sphere("KGammaFluenceSphere",
                                          0.999 * m, 1.000 * m,
                                          0.0, 360.0 * deg, 0.0, 180.0 * deg);
  fKGammaSphereLV = new G4LogicalVolume(solidFluenceSphere, matVacuum, "KGammaFluenceSphere");
  auto* visFluence = new G4VisAttributes(G4Colour(0.2, 0.8, 1.0, 0.2));
  visFluence->SetForceWireframe(true);
  fKGammaSphereLV->SetVisAttributes(visFluence);
  new G4PVPlacement(nullptr, G4ThreeVector(), fKGammaSphereLV,
                    "KGammaFluenceSphere", logicWorld, false, 0, true);

  // Method 2: Direct Edep CPE tissue shell right behind R = 1.005 m
  const G4double rIn      = 1.0050 * m;
  const G4double rCoreIn  = 1.0065 * m;
  const G4double rCoreOut = 1.0075 * m;
  const G4double rOut     = 1.0090 * m;

  auto* solidBuildupFront = new G4Sphere("KGammaCPEFront", rIn, rCoreIn,
                                         0.0, 360.0 * deg, 0.0, 180.0 * deg);
  auto* logicBuildupFront = new G4LogicalVolume(solidBuildupFront, matTissue, "KGammaCPEFront");
  logicBuildupFront->SetVisAttributes(G4VisAttributes::GetInvisible());
  new G4PVPlacement(nullptr, G4ThreeVector(), logicBuildupFront,
                    "KGammaCPEFront", logicWorld, false, 0, true);

  auto* solidCore = new G4Sphere("KGammaTissueCore", rCoreIn, rCoreOut,
                                 0.0, 360.0 * deg, 0.0, 180.0 * deg);
  fKGammaTissueCoreLV = new G4LogicalVolume(solidCore, matTissue, "KGammaTissueCore");
  auto* visCore = new G4VisAttributes(G4Colour(0.1, 0.9, 0.3, 0.15));
  visCore->SetForceWireframe(true);
  fKGammaTissueCoreLV->SetVisAttributes(visCore);
  new G4PVPlacement(nullptr, G4ThreeVector(), fKGammaTissueCoreLV,
                    "KGammaTissueCore", logicWorld, false, 0, true);

  auto* solidBuildupBack = new G4Sphere("KGammaCPEBack", rCoreOut, rOut,
                                        0.0, 360.0 * deg, 0.0, 180.0 * deg);
  auto* logicBuildupBack = new G4LogicalVolume(solidBuildupBack, matTissue, "KGammaCPEBack");
  logicBuildupBack->SetVisAttributes(G4VisAttributes::GetInvisible());
  new G4PVPlacement(nullptr, G4ThreeVector(), logicBuildupBack,
                    "KGammaCPEBack", logicWorld, false, 0, true);

  // Assign fine-cut ScoringRegion to CPE tissue layers
  auto* reg = G4RegionStore::GetInstance()->FindOrCreateRegion("ScoringRegion");
  if (!reg->GetProductionCuts()) {
    auto* cuts = new G4ProductionCuts();
    cuts->SetProductionCut(0.1 * mm, "gamma");
    cuts->SetProductionCut(0.1 * mm, "e-");
    cuts->SetProductionCut(0.1 * mm, "e+");
    reg->SetProductionCuts(cuts);
  }
  reg->AddRootLogicalVolume(logicBuildupFront);
  reg->AddRootLogicalVolume(fKGammaTissueCoreLV);
  reg->AddRootLogicalVolume(logicBuildupBack);

  G4double coreVol = (4.0 / 3.0) * CLHEP::pi * (std::pow(rCoreOut, 3) - std::pow(rCoreIn, 3));
  fKGammaTissueCoreMassKg = (coreVol * matTissue->GetDensity()) / kg;

  G4cout << "\n[DetectorConstruction] Built K-GAMMA BENCHMARK mode:"
         << "\n  - Vacuum fluence sphere at R = 1.000 m (Method 1: Gamma_delta & H*(10))"
         << "\n  - CPE Soft-Tissue scoring core at R = 1.007 m, mass = "
         << fKGammaTissueCoreMassKg << " kg (Method 2: direct Edep)" << G4endl;

  return physWorld;
}

// ============================================================================
// MODE 2: 2-Patient I-131 Isolation Room (ALL WALLS = 200 mm Concrete, H = 3 m)
//   Main room (wall centerlines): 4770 x 4170 mm (Room A: 2485 mm > Room B: 2285 mm)
//   Shared WC (wall centerlines): 1475 x 1500 mm (X: 3295..4770, Y: -1500..0)
// ============================================================================
std::shared_ptr<VoxelPhantomData> DetectorConstruction::GetOrBuildPhantom(const G4String& posName) {
  // Supine uses the exact same voxel grid as standing, rotated externally onto the bed
  G4String posture = (PostureForLocation(posName) == "sitting") ? "sitting" : "standing";
  G4String key = fPhantomMode + "_" + fPhantomSex + "_" + posture;

  auto it = fPhantomCache.find(key);
  if (it != fPhantomCache.end()) {
    return it->second;
  }

  auto data = std::make_shared<VoxelPhantomData>();
  if (fPhantomMode == "ICRP110" && posture == "standing") {
    if (data->LoadOfficialICRP110(fICRPDataDir, fPhantomSex)) {
      data->PrintMassSummary();
      fPhantomCache[key] = data;
      return data;
    }
    G4cout << "[Phantom] Official ICRP110 data not found in '" << fICRPDataDir
           << "' -> using high-resolution ICRP-89/110 BuiltinVoxel ("
           << fPhantomSex << ", " << posture << ", 2x2x5 mm^3)." << G4endl;
  }
  data->BuildAnatomicalVoxel(fPhantomSex, posture);
  data->PrintMassSummary();
  fPhantomCache[key] = data;
  return data;
}

G4VPhysicalVolume* DetectorConstruction::ConstructIsolationRoom() {
  auto* nist = G4NistManager::Instance();
  fMatAir = nist->FindOrBuildMaterial("G4_AIR");

  // World box comfortably enclosing the room (X: [-100,4870], Y: [-1600,4270], Z: [-200,3200])
  auto* solidWorld = new G4Box("World", 5.5 * m, 5.5 * m, 3.6 * m);
  auto* logicWorld = new G4LogicalVolume(solidWorld, fMatAir, "World");
  logicWorld->SetVisAttributes(G4VisAttributes::GetInvisible());
  auto* physWorld = new G4PVPlacement(nullptr, G4ThreeVector(), logicWorld,
                                      "World", nullptr, false, 0, true);

  // 1) Build 200 mm concrete walls (full height 3000 mm, zero ceiling gap), floor, ceiling, doors
  BuildRoomStructure(logicWorld);

  // 2) Build beds & sink counter (non-overlapping with patient containers)
  BuildFurniture(logicWorld);

  // 3) Retrieve cached high-resolution Voxel Phantoms (built once per posture!)
  const G4String srcPosName = (fSourcePatient == "A") ? fPosA : fPosB;
  const G4String tgtPosName = (fSourcePatient == "A") ? fPosB : fPosA;
  const G4String tgtLabel   = (fSourcePatient == "A") ? "B"   : "A";

  fSourceData = GetOrBuildPhantom(srcPosName);
  fTargetData = GetOrBuildPhantom(tgtPosName);

  // 4) Compute world positions & rotations and place phantoms
  G4ThreeVector tgtPos;
  G4RotationMatrix tgtRot;

  ComputePose(fSourcePatient, srcPosName, *fSourceData, fSourcePos, fSourceRot);
  ComputePose(tgtLabel, tgtPosName, *fTargetData, tgtPos, tgtRot);

  // Compute world-space Target AABB (+50 mm CPE margin) for fast StackingAction
  ComputeTargetWorldBBox(*fTargetData, tgtPos, tgtRot, 50.0 * mm);

  auto* srcRotHeap = new G4RotationMatrix(fSourceRot);
  auto* tgtRotHeap = new G4RotationMatrix(tgtRot);

  PlaceVoxelPhantom("Source", *fSourceData, fSourcePos, srcRotHeap, logicWorld, true);
  fTargetVoxelLV = PlaceVoxelPhantom("Target", *fTargetData, tgtPos, tgtRotHeap, logicWorld, false);

  G4cout << "\n[DetectorConstruction] Built ISOLATION ROOM (" << fConfigName << "):"
         << "\n  - Main room (centerlines): 4770 x 4170 mm (Room A: 2485 mm > Room B: 2285 mm)"
         << "\n  - Shared WC (centerlines): 1475 x 1500 mm (X: 3295..4770, Y: -1500..0)"
         << "\n  - ALL walls, floor & ceiling: 200 mm G4_CONCRETE (rho = " << fConcreteRho
         << " g/cm3), full height Z = 0..3000 mm"
         << "\n  - Source Patient " << fSourcePatient << " at '" << srcPosName
         << "' -> " << fSourcePos / mm << " mm (" << fSourceData->modeUsed
         << ", total=" << fSourceData->totalBodyMassKg << " kg, skin="
         << fSourceData->organMassKg[ICRP103::kSkin] << " kg)"
         << "\n  - Target Patient " << tgtLabel << " at '" << tgtPosName
         << "' -> " << tgtPos / mm << " mm (" << fTargetData->modeUsed
         << ", total=" << fTargetData->totalBodyMassKg << " kg, skin="
         << fTargetData->organMassKg[ICRP103::kSkin] << " kg)" << G4endl;

  return physWorld;
}

// ============================================================================
// MODE 3: Decoupled Verification Model (Scenario S03)
//   - Source patient: Fixed thyroid-equivalent soft-tissue ellipsoid (~20.4 cm^3)
//   - Target patient: 6 simultaneous non-perturbing spherical air detectors (R=150 mm)
//     scoring Air Kerma K_air, Ambient Dose Equivalent H*(10), and E_ISO (MCNP F4 style)
// ============================================================================
G4VPhysicalVolume* DetectorConstruction::ConstructDecoupledRoom() {
  auto* nist = G4NistManager::Instance();
  fMatAir = nist->FindOrBuildMaterial("G4_AIR");
  auto* matTissue = nist->FindOrBuildMaterial("G4_TISSUE_SOFT_ICRP");

  auto* solidWorld = new G4Box("World", 5.5 * m, 5.5 * m, 3.6 * m);
  auto* logicWorld = new G4LogicalVolume(solidWorld, fMatAir, "World");
  logicWorld->SetVisAttributes(G4VisAttributes::GetInvisible());
  auto* physWorld = new G4PVPlacement(nullptr, G4ThreeVector(), logicWorld,
                                      "World", nullptr, false, 0, true);

  // Exact same room structure & furniture as S01/S02 (4770x4170, WC 1475x1500, 200 mm concrete)
  BuildRoomStructure(logicWorld);
  BuildFurniture(logicWorld);

  // 1) Thyroid-equivalent ellipsoid source (semi-axes 22 x 13 x 17 mm -> V = 20.37 cm^3, ~20.4 g)
  const G4double ax = 22.0 * mm, ay = 13.0 * mm, az = 17.0 * mm;
  fThyroidSemiAxes.set(ax, ay, az);

  const G4String srcPosName = (fSourcePatient == "A") ? fPosA : fPosB;
  if (srcPosName == "sofa") {
    G4double sx = (fSourcePatient == "A") ? 2040.0 * mm : 2930.0 * mm;
    fThyroidSourcePos.set(sx, 2350.0 * mm, 1100.0 * mm);
  } else { // "bed" (default: neck/thyroid region lying on bed)
    G4double bx = (fSourcePatient == "A") ? 570.0 * mm : 4200.0 * mm;
    fThyroidSourcePos.set(bx, 3550.0 * mm, 750.0 * mm);
  }

  auto* solidThyroid = new G4Ellipsoid("ThyroidSourceEllipsoid", ax, ay, az);
  auto* logicThyroid = new G4LogicalVolume(solidThyroid, matTissue, "ThyroidSourceEllipsoid");
  auto* visSrc = new G4VisAttributes(G4Colour(1.0, 0.15, 0.15, 0.90));
  visSrc->SetForceSolid(true);
  logicThyroid->SetVisAttributes(visSrc);
  new G4PVPlacement(nullptr, fThyroidSourcePos, logicThyroid,
                    "ThyroidSourceEllipsoid", logicWorld, false, 0, true);

  // 2) Six non-perturbing spherical detectors (R = 150 mm, G4_AIR -> exact MCNP F4 cell tally)
  const G4double rDet = 150.0 * mm;
  fDecoupledDetVolM3 = (4.0 / 3.0) * CLHEP::pi * std::pow(rDet / m, 3);
  auto* solidDet = new G4Sphere("TargetDetectorSphere", 0.0, rDet,
                                0.0, 360.0 * deg, 0.0, 180.0 * deg);
  fDecoupledDetLV = new G4LogicalVolume(solidDet, fMatAir, "TargetDetectorSphere");
  auto* visDet = new G4VisAttributes(G4Colour(0.15, 0.85, 0.35, 0.45));
  visDet->SetForceSolid(true);
  fDecoupledDetLV->SetVisAttributes(visDet);

  const bool srcIsA = (fSourcePatient == "A");
  G4ThreeVector detPositions[kNumDecoupledDets] = {
    // 0: Bed_Target (other patient's bed, torso center)
    G4ThreeVector(srcIsA ? 4200.0 * mm : 570.0 * mm,  3050.0 * mm,  750.0 * mm),
    // 1: Sofa_Target (other patient's sofa, torso center)
    G4ThreeVector(srcIsA ? 2930.0 * mm : 2040.0 * mm, 2350.0 * mm, 1000.0 * mm),
    // 2: WC (inside shared WC, sitting torso center)
    G4ThreeVector(3720.0 * mm, -1055.0 * mm, 950.0 * mm),
    // 3: Sink (in front of sink counter, Y=780 clears counter Y=620 by 10 mm)
    G4ThreeVector(900.0 * mm, 780.0 * mm, 1000.0 * mm),
    // 4: CorridorA (open walkway in front of Room A)
    G4ThreeVector(1650.0 * mm, 1250.0 * mm, 1000.0 * mm),
    // 5: CorridorB (open walkway in front of Room B, path to WC)
    G4ThreeVector(3450.0 * mm, 1250.0 * mm, 1000.0 * mm)
  };

  for (G4int d = 0; d < kNumDecoupledDets; ++d) {
    new G4PVPlacement(nullptr, detPositions[d], fDecoupledDetLV,
                      G4String("Det_") + GetDecoupledDetName(d), logicWorld, false, d, true);
  }

  G4double thyVolCm3 = (4.0 / 3.0) * CLHEP::pi * (ax / cm) * (ay / cm) * (az / cm);
  G4cout << "\n[DetectorConstruction] Built DECOUPLED ROOM (" << fConfigName << "):"
         << "\n  - Source Patient " << fSourcePatient << " Thyroid Ellipsoid (" << thyVolCm3
         << " cm^3, G4_TISSUE_SOFT_ICRP) at '" << srcPosName << "' -> " << fThyroidSourcePos / mm << " mm"
         << "\n  - Placed " << kNumDecoupledDets << " spherical air detectors (R = " << (rDet / mm)
         << " mm, V = " << (fDecoupledDetVolM3 * 1e6) << " cm^3) for Target Patient "
         << (srcIsA ? "B" : "A") << G4endl;

  return physWorld;
}

void DetectorConstruction::BuildRoomStructure(G4LogicalVolume* logicWorld) {
  auto* nist = G4NistManager::Instance();

  G4Material* matConcrete = nullptr;
  if (std::abs(fConcreteRho - 2.30) < 0.005) {
    matConcrete = nist->FindOrBuildMaterial("G4_CONCRETE");
  } else {
    G4String cname = "CustomConcrete_" + std::to_string(static_cast<int>(fConcreteRho * 100));
    matConcrete = G4Material::GetMaterial(cname, false);
    if (!matConcrete) {
      matConcrete = nist->BuildMaterialWithNewDensity(cname, "G4_CONCRETE", fConcreteRho * g / cm3);
    }
  }

  auto* matPb = nist->FindOrBuildMaterial("G4_Pb");
  G4Material* matWood = G4Material::GetMaterial("WoodDoor", false);
  if (!matWood) {
    matWood = nist->BuildMaterialWithNewDensity("WoodDoor", "G4_CELLULOSE_CELLOPHANE", 0.65 * g / cm3);
  }

  auto* visWall = new G4VisAttributes(G4Colour(0.72, 0.72, 0.75, 0.30));
  visWall->SetForceSolid(true);
  auto* visPartition = new G4VisAttributes(G4Colour(0.35, 0.55, 0.85, 0.65));
  visPartition->SetForceSolid(true);
  auto* visSlab = new G4VisAttributes(G4Colour(0.60, 0.60, 0.62, 0.15));
  visSlab->SetForceWireframe(true);
  auto* visWoodDoor = new G4VisAttributes(G4Colour(0.65, 0.42, 0.22, 0.75));
  visWoodDoor->SetForceSolid(true);
  auto* visPbDoor = new G4VisAttributes(G4Colour(0.30, 0.30, 0.38, 0.85));
  visPbDoor->SetForceSolid(true);

  // Helper: place axis-aligned box by exact [x0, x1], [y0, y1], [z0, z1] in mm with overlap check
  auto placeBox = [&](const G4String& name,
                      G4double x0, G4double x1,
                      G4double y0, G4double y1,
                      G4double z0, G4double z1,
                      G4Material* mat,
                      G4VisAttributes* vis) {
    G4double hx = 0.5 * (x1 - x0) * mm;
    G4double hy = 0.5 * (y1 - y0) * mm;
    G4double hz = 0.5 * (z1 - z0) * mm;
    G4ThreeVector center(0.5 * (x0 + x1) * mm, 0.5 * (y0 + y1) * mm, 0.5 * (z0 + z1) * mm);
    auto* solid = new G4Box(name, hx, hy, hz);
    auto* logic = new G4LogicalVolume(solid, mat, name);
    logic->SetVisAttributes(vis);
    new G4PVPlacement(nullptr, center, logic, name, logicWorld, false, 0, true);
  };

  // Floor slab (200 mm concrete) & Ceiling slab (200 mm concrete)
  // Covers main room + WC down to Y = -1600 mm (WC bottom wall centerline Y = -1500 mm)
  placeBox("FloorSlab",   -100, 4870, -1600, 4270, -200,    0, matConcrete, visSlab);
  placeBox("CeilingSlab", -100, 4870, -1600, 4270, 3000, 3200, matConcrete, visSlab);

  // Perimeter walls (ALL 200 mm concrete, Z = 0..3000 mm)
  // Centerlines: X_left = 0, X_right = 4770 (width 4770 mm), Y_bottom = 0, Y_top = 4170 (depth 4170 mm)
  placeBox("Wall_Top",   -100, 4870,  4070, 4270, 0, 3000, matConcrete, visWall);
  placeBox("Wall_Left",  -100,  100,  -100, 4070, 0, 3000, matConcrete, visWall);
  placeBox("Wall_Right", 4670, 4870, -1600, 4070, 0, 3000, matConcrete, visWall);

  // Central Partition Wall A-B: 200 mm concrete, full height Z = 0..3000 mm, NO ceiling gap!
  // Centerline X = 2485 mm -> Room A = 2485 mm (wider) > Room B = 2285 mm (narrower by 200 mm)
  placeBox("Wall_Partition_AB", 2385, 2585, 1850, 4070, 0, 3000, matConcrete, visPartition);

  // Main Bottom Wall segments along centerline Y = 0 (Y = [-100, +100])
  placeBox("Wall_Bottom_Left",    100, 1950, -100, 100,    0, 3000, matConcrete, visWall);
  // Main Entrance Door (3 mm Pb shielded core, X = [1950, 2850], Z = [0, 2100]) + concrete transom
  placeBox("Door_Main_Pb",       1950, 2850,   -1.5, 1.5,  0, 2100, matPb,       visPbDoor);
  placeBox("Wall_MainDoor_Top",  1950, 2850, -100, 100, 2100, 3000, matConcrete, visWall);
  placeBox("Wall_Bottom_Mid",    2850, 3195, -100, 100,    0, 3000, matConcrete, visWall);

  // WC Enclosure (ALL 200 mm concrete, Z = 0..3000 mm)
  // Centerlines: X = 3295..4770 (1475 mm), Y = -1500..0 (1500 mm) => 1475 x 1500 mm!
  placeBox("Wall_WC_Left",       3195, 3395, -1600,   100, 0, 3000, matConcrete, visWall);
  placeBox("Wall_WC_Bottom",     3395, 4670, -1600, -1400, 0, 3000, matConcrete, visWall);
  placeBox("Wall_WC_Top_Left",   3395, 3650,  -100,   100, 0, 3000, matConcrete, visWall);
  placeBox("Wall_WC_Top_Right",  4450, 4670,  -100,   100, 0, 3000, matConcrete, visWall);
  // WC Door (40 mm non-leaded wood, X = [3650, 4450], Z = [0, 2100]) + concrete transom
  placeBox("Door_WC_Wood",       3650, 4450,   -20,    20, 0, 2100, matWood,     visWoodDoor);
  placeBox("Wall_WCDoor_Top",    3650, 4450,  -100,   100, 2100, 3000, matConcrete, visWall);
}

void DetectorConstruction::BuildFurniture(G4LogicalVolume* logicWorld) {
  auto* nist = G4NistManager::Instance();
  G4Material* matFoam = G4Material::GetMaterial("MattressFoam", false);
  if (!matFoam) {
    matFoam = nist->BuildMaterialWithNewDensity("MattressFoam", "G4_POLYETHYLENE", 0.08 * g / cm3);
  }
  G4Material* matWood = G4Material::GetMaterial("WoodDoor", false);
  if (!matWood) {
    matWood = nist->BuildMaterialWithNewDensity("WoodDoor", "G4_CELLULOSE_CELLOPHANE", 0.65 * g / cm3);
  }

  auto* visBed = new G4VisAttributes(G4Colour(0.88, 0.92, 0.98, 0.65));
  visBed->SetForceSolid(true);
  auto* visSink = new G4VisAttributes(G4Colour(0.75, 0.85, 0.85, 0.65));
  visSink->SetForceSolid(true);

  auto placeBox = [&](const G4String& name,
                      G4double x0, G4double x1,
                      G4double y0, G4double y1,
                      G4double z0, G4double z1,
                      G4Material* mat,
                      G4VisAttributes* vis) {
    auto* solid = new G4Box(name, 0.5*(x1-x0)*mm, 0.5*(y1-y0)*mm, 0.5*(z1-z0)*mm);
    auto* logic = new G4LogicalVolume(solid, mat, name);
    logic->SetVisAttributes(vis);
    new G4PVPlacement(nullptr, G4ThreeVector(0.5*(x0+x1)*mm, 0.5*(y0+y1)*mm, 0.5*(z0+z1)*mm),
                      logic, name, logicWorld, false, 0, true);
  };

  // Bed A (X: [120, 1020], Y: [2050, 4050], Z: [0, 560])
  placeBox("Bed_A", 120, 1020, 2050, 4050, 0, 560, matFoam, visBed);
  // Bed B (X: [3750, 4650], Y: [2050, 4050], Z: [0, 560])
  placeBox("Bed_B", 3750, 4650, 2050, 4050, 0, 560, matFoam, visBed);
  // Sink counter against bottom-left wall (X: [120, 1500], Y: [105, 620], Z: [0, 850])
  placeBox("Sink_Counter", 120, 1500, 105, 620, 0, 850, matWood, visSink);
}

G4LogicalVolume* DetectorConstruction::PlaceVoxelPhantom(const G4String& prefix,
                                                         const VoxelPhantomData& data,
                                                         const G4ThreeVector& pos,
                                                         G4RotationMatrix* rot,
                                                         G4LogicalVolume* motherLV,
                                                         G4bool isSource) {
  auto* matAir = data.materials[0];

  auto* containerSolid = new G4Box(prefix + "Container",
                                   data.GetContainerHalfX(),
                                   data.GetContainerHalfY(),
                                   data.GetContainerHalfZ());
  auto* containerLV = new G4LogicalVolume(containerSolid, matAir, prefix + "Container");

  // Assign fine-cut ScoringRegion to the target phantom for accurate organ electron transport
  if (!isSource) {
    auto* reg = G4RegionStore::GetInstance()->FindOrCreateRegion("ScoringRegion");
    if (!reg->GetProductionCuts()) {
      auto* cuts = new G4ProductionCuts();
      cuts->SetProductionCut(0.1 * mm, "gamma");
      cuts->SetProductionCut(0.1 * mm, "e-");
      cuts->SetProductionCut(0.1 * mm, "e+");
      reg->SetProductionCuts(cuts);
    }
    reg->AddRootLogicalVolume(containerLV);
  }

  auto* visCont = new G4VisAttributes(isSource ? G4Colour(1.0, 0.25, 0.25, 0.35)
                                               : G4Colour(0.15, 0.85, 0.35, 0.35));
  visCont->SetForceWireframe(true);
  containerLV->SetVisAttributes(visCont);

  auto* containerPV = new G4PVPlacement(rot, pos, containerLV, prefix + "Container",
                                        motherLV, false, 0, true);

  // Regular Voxel Navigation (G4PhantomParameterisation + SetSkipEqualMaterials(true))
  // Skips contiguous same-organ/air voxels in a single step while stopping cleanly at every organ boundary
  auto* param = new G4PhantomParameterisation();
  param->SetVoxelDimensions(data.halfDimX, data.halfDimY, data.halfDimZ);
  param->SetNoVoxels(static_cast<size_t>(data.nVoxelX),
                     static_cast<size_t>(data.nVoxelY),
                     static_cast<size_t>(data.nVoxelZ));

  std::vector<G4Material*> matsCopy = data.materials;
  param->SetMaterials(matsCopy);
  param->SetMaterialIndices(const_cast<size_t*>(data.matIDs.data()));
  param->BuildContainerSolid(containerPV);
  param->CheckVoxelsFillContainer(data.GetContainerHalfX(),
                                  data.GetContainerHalfY(),
                                  data.GetContainerHalfZ());
  param->SetSkipEqualMaterials(true);

  auto* voxelSolid = new G4Box(prefix + "Voxel", data.halfDimX, data.halfDimY, data.halfDimZ);
  auto* voxelLV    = new G4LogicalVolume(voxelSolid, matAir, prefix + "Voxel");
  voxelLV->SetVisAttributes(G4VisAttributes::GetInvisible());

  const G4int nTot = data.nVoxelX * data.nVoxelY * data.nVoxelZ;
  auto* phantomPV = new G4PVParameterised(prefix + "Voxel", voxelLV, containerLV,
                                          kXAxis, nTot, param);
  phantomPV->SetRegularStructureId(1); // Activates G4RegularNavigation

  return voxelLV;
}

void DetectorConstruction::ComputeTargetWorldBBox(const VoxelPhantomData& data,
                                                  const G4ThreeVector& pos,
                                                  const G4RotationMatrix& rot,
                                                  G4double margin) {
  const G4double hx = data.GetContainerHalfX();
  const G4double hy = data.GetContainerHalfY();
  const G4double hz = data.GetContainerHalfZ();
  const G4RotationMatrix rActive = rot.inverse();

  G4double minX = std::numeric_limits<G4double>::max();
  G4double minY = std::numeric_limits<G4double>::max();
  G4double minZ = std::numeric_limits<G4double>::max();
  G4double maxX = std::numeric_limits<G4double>::lowest();
  G4double maxY = std::numeric_limits<G4double>::lowest();
  G4double maxZ = std::numeric_limits<G4double>::lowest();

  for (int sx : {-1, 1}) {
    for (int sy : {-1, 1}) {
      for (int sz : {-1, 1}) {
        G4ThreeVector corner(sx * hx, sy * hy, sz * hz);
        G4ThreeVector w = rActive * corner + pos;
        minX = std::min(minX, w.x()); maxX = std::max(maxX, w.x());
        minY = std::min(minY, w.y()); maxY = std::max(maxY, w.y());
        minZ = std::min(minZ, w.z()); maxZ = std::max(maxZ, w.z());
      }
    }
  }
  fTargetBBoxMin.set(minX - margin, minY - margin, minZ - margin);
  fTargetBBoxMax.set(maxX + margin, maxY + margin, maxZ + margin);
}

G4String DetectorConstruction::PostureForLocation(const G4String& posName) const {
  if (posName == "sofa" || posName == "wc") return "sitting";
  if (posName == "bed") return "supine";
  return "standing";
}

void DetectorConstruction::ComputePose(const G4String& patientLabel,
                                       const G4String& posName,
                                       const VoxelPhantomData& data,
                                       G4ThreeVector& outPos,
                                       G4RotationMatrix& outRot) const {
  outRot = G4RotationMatrix();
  const G4double hX = data.GetContainerHalfX();
  const G4double hY = data.GetContainerHalfY();
  const G4double hZ = data.GetContainerHalfZ();

  if (posName == "bed") {
    G4RotationMatrix rActive;
    rActive.rotateZ(180.0 * deg);
    rActive.rotateX(-90.0 * deg); // head at +Y, face up at +Z
    outRot = rActive.inverse();

    G4double bedX = (patientLabel == "A") ? 570.0 * mm : 4200.0 * mm;
    G4double bedY = 3050.0 * mm;
    G4double bedZ = 565.0 * mm + hY; // rests cleanly 5 mm above mattress top (Z = 560 mm)
    outPos.set(bedX, bedY, bedZ);
  }
  else if (posName == "sofa") {
    G4RotationMatrix rActive;
    if (patientLabel == "A") {
      rActive.rotateZ(90.0 * deg); // face -X
      outRot = rActive.inverse();
      // Back edge clears partition wall left face X = 2385 by 15 mm
      outPos.set(2370.0 * mm - hY, 2350.0 * mm, 5.0 * mm + hZ);
    } else {
      rActive.rotateZ(-90.0 * deg); // face +X
      outRot = rActive.inverse();
      // Back edge clears partition wall right face X = 2585 by 15 mm
      outPos.set(2600.0 * mm + hY, 2350.0 * mm, 5.0 * mm + hZ);
    }
  }
  else if (posName == "wc") {
    // Sitting on toilet facing +Y (toward WC door)
    outRot = G4RotationMatrix();
    // Back edge clears WC bottom wall inner face Y = -1400 mm (centerline -1500 mm) by 15 mm
    outPos.set(3720.0 * mm, -1385.0 * mm + hY, 5.0 * mm + hZ);
  }
  else if (posName == "sink") {
    // Standing in front of sink counter (Y = 620), facing -Y
    G4RotationMatrix rActive;
    rActive.rotateZ(180.0 * deg);
    outRot = rActive.inverse();
    outPos.set(900.0 * mm, 640.0 * mm + hY, 5.0 * mm + hZ);
  }
  else if (posName == "corridorA") {
    // Standing/walking in open walkway on Compartment A side, facing +X
    G4RotationMatrix rActive;
    rActive.rotateZ(-90.0 * deg);
    outRot = rActive.inverse();
    outPos.set(1650.0 * mm, 1250.0 * mm, 5.0 * mm + hZ);
  }
  else { // corridorB
    // Standing/walking in open walkway on Compartment B side (near WC door), facing -X
    G4RotationMatrix rActive;
    rActive.rotateZ(90.0 * deg);
    outRot = rActive.inverse();
    outPos.set(3450.0 * mm, 1250.0 * mm, 5.0 * mm + hZ);
  }
  (void)hX;
}
