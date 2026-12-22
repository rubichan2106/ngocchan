#ifndef VOXELPHANTOMDATA_HH
#define VOXELPHANTOMDATA_HH

#include "ICRP103Organs.hh"
#include "G4Material.hh"
#include "G4ThreeVector.hh"
#include "G4String.hh"

#include <array>
#include <cstdint>
#include <vector>

struct VoxelPhantomData {
  G4String modeUsed;     // "ICRP110" or "BuiltinVoxel"
  G4String sex;          // "male" or "female"
  G4String posture;      // "standing", "supine", "sitting"

  G4int nVoxelX = 0;
  G4int nVoxelY = 0;
  G4int nVoxelZ = 0;
  G4double halfDimX = 0.0; // Geant4 length units (mm)
  G4double halfDimY = 0.0;
  G4double halfDimZ = 0.0;

  // Distinct G4Material* per voxel material ID (0 = Air, 1..N = organs/tissues)
  // Using distinct pointers per ICRP 103 organ guarantees G4PhantomParameterisation
  // SkipEqualMaterials(true) stops cleanly at every organ boundary!
  std::vector<G4Material*> materials;

  // Per-voxel material ID (size = nVoxelX * nVoxelY * nVoxelZ)
  // Layout matches G4PhantomParameterisation: idx = iz * (nx * ny) + iy * nx + ix
  std::vector<size_t> matIDs;

  // Per-voxel canonical ICRP 103 organ ID (0..15)
  std::vector<uint8_t> organIDs;

  // Exact organ masses [kg] computed from voxel volume * material density
  std::array<G4double, ICRP103::kNumOrgans> organMassKg{};
  G4double totalBodyMassKg = 0.0;

  // Pre-indexed voxel lists for O(1) organ-weighted I-131 source sampling
  std::vector<size_t> thyroidVoxels;
  std::vector<size_t> bladderVoxels;
  std::vector<size_t> stomachVoxels;
  std::vector<size_t> salivaryVoxels;
  std::vector<size_t> wholeBodyVoxels;

  // Bounding half-extents of the container box
  G4double GetContainerHalfX() const { return nVoxelX * halfDimX; }
  G4double GetContainerHalfY() const { return nVoxelY * halfDimY; }
  G4double GetContainerHalfZ() const { return nVoxelZ * halfDimZ; }

  // Linear voxel index matching G4PhantomParameterisation
  inline size_t GetIndex(G4int ix, G4int iy, G4int iz) const {
    return static_cast<size_t>(iz) * (static_cast<size_t>(nVoxelX) * nVoxelY)
         + static_cast<size_t>(iy) * nVoxelX
         + static_cast<size_t>(ix);
  }

  // Convert linear index back to local center position inside phantom container
  G4ThreeVector IndexToLocalPos(size_t idx, G4bool randomJitter = true) const;

  // Load official ICRP 110 dataset (ICRPdata/MaleData.dat or FemaleData.dat)
  G4bool LoadOfficialICRP110(const G4String& dataDir, const G4String& sexStr);

  // Build ICRP-89/110 calibrated high-resolution anatomical ICRP-103 voxel phantom
  // Resolution: 2.0 x 2.0 x 5.0 mm^3 -> ~2.0 mm skin thickness (~3.5 kg), ~73 kg male
  void BuildAnatomicalVoxel(const G4String& sexStr, const G4String& postureStr);

  void PrintMassSummary() const;

private:
  void BuildStandardTissueMaterials();
  void BuildICRP110Materials();
  void FinalizeMassesAndSourceIndices();
};

#endif
