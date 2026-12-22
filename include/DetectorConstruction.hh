#ifndef DETECTORCONSTRUCTION_HH
#define DETECTORCONSTRUCTION_HH

#include "VoxelPhantomData.hh"
#include "G4VUserDetectorConstruction.hh"
#include "G4RotationMatrix.hh"
#include "G4ThreeVector.hh"
#include "G4String.hh"

#include <map>
#include <memory>

class G4VPhysicalVolume;
class G4LogicalVolume;
class G4Material;
class DetectorMessenger;

class DetectorConstruction : public G4VUserDetectorConstruction {
public:
  DetectorConstruction();
  ~DetectorConstruction() override;

  G4VPhysicalVolume* Construct() override;

  // Configuration setters (called by DetectorMessenger before /run/initialize or reinit)
  void SetSimMode(const G4String& mode);            // "kgamma" or "room"
  void SetPhantomMode(const G4String& mode);        // "ICRP110" or "BuiltinVoxel"
  void SetPhantomSex(const G4String& sex);          // "male" or "female"
  void SetICRPDataDir(const G4String& dir);         // path to ICRPdata/
  void SetConcreteDensity(G4double density_g_cm3);  // default 2.30 g/cm3 (NIST) or 2.35
  void SetSourcePatient(const G4String& who);       // "A" or "B"
  void SetPatientAPos(const G4String& pos);         // "bed", "sofa", "wc", "sink", "corridorA", "corridorB"
  void SetPatientBPos(const G4String& pos);         // "bed", "sofa", "wc", "sink", "corridorA", "corridorB"
  void SetConfigName(const G4String& name);         // label for output files

  // Getters for PrimaryGeneratorAction / SteppingAction / StackingAction / RunAction
  const G4String& GetSimMode() const { return fSimMode; }
  const G4String& GetPhantomMode() const { return fPhantomMode; }
  const G4String& GetPhantomSex() const { return fPhantomSex; }
  const G4String& GetSourcePatient() const { return fSourcePatient; }
  const G4String& GetPatientAPos() const { return fPosA; }
  const G4String& GetPatientBPos() const { return fPosB; }
  const G4String& GetConfigName() const { return fConfigName; }

  const VoxelPhantomData* GetSourcePhantomData() const { return fSourceData.get(); }
  const VoxelPhantomData* GetTargetPhantomData() const { return fTargetData.get(); }

  // World placement of source phantom (for transforming local voxel coords -> world coords)
  const G4ThreeVector& GetSourceTranslation() const { return fSourcePos; }
  const G4RotationMatrix& GetSourceRotation() const { return fSourceRot; }

  // World-space Target AABB (+30 mm CPE margin) & Air material pointer for StackingAction
  const G4ThreeVector& GetTargetBBoxMin() const { return fTargetBBoxMin; }
  const G4ThreeVector& GetTargetBBoxMax() const { return fTargetBBoxMax; }
  const G4Material* GetAirMaterial() const { return fMatAir; }

  // Scoring logical volumes (fast pointer comparison in SteppingAction)
  G4LogicalVolume* GetTargetVoxelLV() const { return fTargetVoxelLV; }
  G4LogicalVolume* GetKGammaFluenceSphereLV() const { return fKGammaSphereLV; }
  G4LogicalVolume* GetKGammaTissueShellLV() const { return fKGammaTissueCoreLV; }
  G4double GetKGammaTissueShellMassKg() const { return fKGammaTissueCoreMassKg; }
  G4double GetKGammaRadiusM() const { return fKGammaRadiusM; }

  // Mode 3 ("decoupled"): Fixed thyroid-ellipsoid source + 6 spherical air detectors (MCNP F4 style)
  static constexpr G4int kNumDecoupledDets = 6;
  G4LogicalVolume* GetDecoupledDetLV() const { return fDecoupledDetLV; }
  G4double GetDecoupledDetVolM3() const { return fDecoupledDetVolM3; }
  const G4ThreeVector& GetThyroidSourcePos() const { return fThyroidSourcePos; }
  const G4ThreeVector& GetThyroidSemiAxes() const { return fThyroidSemiAxes; }
  static const char* GetDecoupledDetName(G4int idx) {
    static const char* names[kNumDecoupledDets] = {
      "Bed_Target", "Sofa_Target", "WC", "Sink", "CorridorA", "CorridorB"
    };
    return (idx >= 0 && idx < kNumDecoupledDets) ? names[idx] : "Unknown";
  }

private:
  G4VPhysicalVolume* ConstructKGammaBenchmark();
  G4VPhysicalVolume* ConstructIsolationRoom();
  G4VPhysicalVolume* ConstructDecoupledRoom();

  void BuildRoomStructure(G4LogicalVolume* logicWorld);
  void BuildFurniture(G4LogicalVolume* logicWorld);
  std::shared_ptr<VoxelPhantomData> GetOrBuildPhantom(const G4String& posName);
  G4LogicalVolume* PlaceVoxelPhantom(const G4String& prefix,
                                     const VoxelPhantomData& data,
                                     const G4ThreeVector& pos,
                                     G4RotationMatrix* rot,
                                     G4LogicalVolume* motherLV,
                                     G4bool isSource);

  void ComputePose(const G4String& patientLabel,
                   const G4String& posName,
                   const VoxelPhantomData& data,
                   G4ThreeVector& outPos,
                   G4RotationMatrix& outRot) const;

  void ComputeTargetWorldBBox(const VoxelPhantomData& data,
                              const G4ThreeVector& pos,
                              const G4RotationMatrix& rot,
                              G4double margin);

  G4String PostureForLocation(const G4String& posName) const;

  DetectorMessenger* fMessenger = nullptr;

  G4String fSimMode       = "room";         // "kgamma" or "room"
  G4String fPhantomMode   = "ICRP110";      // tries ICRP110 first, auto-falls back to BuiltinVoxel
  G4String fPhantomSex    = "male";
  G4String fICRPDataDir   = "ICRPdata";
  G4double fConcreteRho   = 2.30;           // g/cm3 (NIST G4_CONCRETE)
  G4String fSourcePatient = "A";
  G4String fPosA          = "bed";
  G4String fPosB          = "bed";
  G4String fConfigName    = "C1_AtoB_Bed_Bed";

  // Cache built voxel phantoms by (mode + sex + posture) across all batch configs
  std::map<G4String, std::shared_ptr<VoxelPhantomData>> fPhantomCache;
  std::shared_ptr<VoxelPhantomData> fSourceData;
  std::shared_ptr<VoxelPhantomData> fTargetData;
  G4ThreeVector fSourcePos;
  G4RotationMatrix fSourceRot;

  G4ThreeVector fTargetBBoxMin;
  G4ThreeVector fTargetBBoxMax;
  G4Material* fMatAir = nullptr;

  G4LogicalVolume* fTargetVoxelLV       = nullptr;
  G4LogicalVolume* fKGammaSphereLV      = nullptr;
  G4LogicalVolume* fKGammaTissueCoreLV  = nullptr;
  G4double fKGammaTissueCoreMassKg      = 0.0;
  G4double fKGammaRadiusM               = 1.0;

  G4LogicalVolume* fDecoupledDetLV      = nullptr;
  G4double fDecoupledDetVolM3           = 0.0;
  G4ThreeVector fThyroidSourcePos;
  G4ThreeVector fThyroidSemiAxes;
};

#endif
