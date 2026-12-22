#ifndef VOXELNESTEDPARAM_HH
#define VOXELNESTEDPARAM_HH

#include "G4VNestedParameterisation.hh"
#include "G4VTouchable.hh"
#include "G4ThreeVector.hh"
#include "G4Types.hh"

#include <vector>

class G4VPhysicalVolume;
class G4VSolid;
class G4Material;

class VoxelNestedParam : public G4VNestedParameterisation {
public:
  VoxelNestedParam(const G4ThreeVector& halfVoxelSize,
                   const std::vector<G4Material*>& materials,
                   const std::vector<size_t>& matIDs,
                   G4int nx, G4int ny, G4int nz);
  ~VoxelNestedParam() override = default;

  G4Material* ComputeMaterial(G4VPhysicalVolume* currentVol,
                              const G4int repNo,
                              const G4VTouchable* parentTouch) override;

  G4int GetNumberOfMaterials() const override;
  G4Material* GetMaterial(G4int idx) const override;

  void ComputeTransformation(const G4int copyNo, G4VPhysicalVolume* physVol) const override;

private:
  G4double fHalfX, fHalfY, fHalfZ;
  G4int fNX, fNY, fNZ;
  const std::vector<G4Material*>& fMaterials;
  const std::vector<size_t>& fMatIDs;
  std::vector<G4double> fZCenters;
};

#endif
