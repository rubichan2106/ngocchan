#include "VoxelNestedParam.hh"

#include "G4VPhysicalVolume.hh"
#include "G4VTouchable.hh"
#include "G4Material.hh"

VoxelNestedParam::VoxelNestedParam(const G4ThreeVector& halfVoxelSize,
                                   const std::vector<G4Material*>& materials,
                                   const std::vector<size_t>& matIDs,
                                   G4int nx, G4int ny, G4int nz)
  : fHalfX(halfVoxelSize.x()),
    fHalfY(halfVoxelSize.y()),
    fHalfZ(halfVoxelSize.z()),
    fNX(nx), fNY(ny), fNZ(nz),
    fMaterials(materials),
    fMatIDs(matIDs)
{
  fZCenters.resize(fNZ);
  for (G4int iz = 0; iz < fNZ; ++iz) {
    fZCenters[iz] = (-fNZ + 1 + 2 * iz) * fHalfZ;
  }
}

G4Material* VoxelNestedParam::ComputeMaterial(G4VPhysicalVolume* /*currentVol*/,
                                              const G4int repNo,
                                              const G4VTouchable* parentTouch) {
  if (!parentTouch) return fMaterials[0];
  G4int ix = parentTouch->GetReplicaNumber(0);
  G4int iy = parentTouch->GetReplicaNumber(1);
  G4int iz = repNo;

  size_t idx = static_cast<size_t>(iz) * (fNX * fNY)
             + static_cast<size_t>(iy) * fNX
             + static_cast<size_t>(ix);

  if (idx >= fMatIDs.size()) return fMaterials[0];
  size_t mIdx = fMatIDs[idx];
  if (mIdx >= fMaterials.size()) return fMaterials[0];
  return fMaterials[mIdx];
}

G4int VoxelNestedParam::GetNumberOfMaterials() const {
  return static_cast<G4int>(fMaterials.size());
}

G4Material* VoxelNestedParam::GetMaterial(G4int idx) const {
  return fMaterials[static_cast<size_t>(idx)];
}

void VoxelNestedParam::ComputeTransformation(const G4int copyNo,
                                             G4VPhysicalVolume* physVol) const {
  physVol->SetTranslation(G4ThreeVector(0.0, 0.0, fZCenters[copyNo]));
}
