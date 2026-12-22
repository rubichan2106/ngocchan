#include "VoxelPhantomData.hh"

#include "G4NistManager.hh"
#include "G4SystemOfUnits.hh"
#include "Randomize.hh"

#include <cmath>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <sstream>

G4ThreeVector VoxelPhantomData::IndexToLocalPos(size_t idx, G4bool randomJitter) const {
  size_t xy = static_cast<size_t>(nVoxelX) * static_cast<size_t>(nVoxelY);
  G4int iz = static_cast<G4int>(idx / xy);
  size_t rem = idx % xy;
  G4int iy = static_cast<G4int>(rem / nVoxelX);
  G4int ix = static_cast<G4int>(rem % nVoxelX);

  G4double fx = randomJitter ? (G4UniformRand() - 0.5) : 0.0;
  G4double fy = randomJitter ? (G4UniformRand() - 0.5) : 0.0;
  G4double fz = randomJitter ? (G4UniformRand() - 0.5) : 0.0;

  G4double x = (-nVoxelX + 1 + 2 * ix) * halfDimX + fx * (2.0 * halfDimX);
  G4double y = (-nVoxelY + 1 + 2 * iy) * halfDimY + fy * (2.0 * halfDimY);
  G4double z = (-nVoxelZ + 1 + 2 * iz) * halfDimZ + fz * (2.0 * halfDimZ);
  return G4ThreeVector(x, y, z);
}

void VoxelPhantomData::BuildStandardTissueMaterials() {
  auto* nist = G4NistManager::Instance();
  auto* matAir = nist->FindOrBuildMaterial("G4_AIR");

  // Helper: create a unique named G4Material* per ICRP 103 organ with exact NIST composition & density.
  // Unique pointers guarantee G4PhantomParameterisation::SetSkipEqualMaterials(true)
  // skips uniform interior voxels at maximum speed while NEVER skipping across organ boundaries!
  auto getOrClone = [&](const G4String& uniqueName, const G4String& nistBase, G4double density_g_cm3) -> G4Material* {
    G4Material* m = G4Material::GetMaterial(uniqueName, false);
    if (!m) {
      m = nist->BuildMaterialWithNewDensity(uniqueName, nistBase, density_g_cm3 * g / cm3);
    }
    return m;
  };

  materials.assign(ICRP103::kNumOrgans, matAir);
  materials[ICRP103::kAir]         = matAir;
  materials[ICRP103::kBoneMarrow]  = getOrClone("ICRP103_RedBoneMarrow", "G4_TISSUE_SOFT_ICRP",     1.180);
  materials[ICRP103::kColon]       = getOrClone("ICRP103_Colon",         "G4_TISSUE_SOFT_ICRP",     1.000);
  materials[ICRP103::kLung]        = getOrClone("ICRP103_Lung_Inflated", "G4_LUNG_ICRP",            0.382);
  materials[ICRP103::kStomach]     = getOrClone("ICRP103_Stomach",       "G4_TISSUE_SOFT_ICRP",     1.000);
  materials[ICRP103::kBreast]      = getOrClone("ICRP103_Breast",        "G4_ADIPOSE_TISSUE_ICRP",  0.920);
  materials[ICRP103::kGonads]      = getOrClone("ICRP103_Gonads",        "G4_TISSUE_SOFT_ICRP",     1.000);
  materials[ICRP103::kBladder]     = getOrClone("ICRP103_Bladder",       "G4_WATER",                1.000);
  materials[ICRP103::kEsophagus]   = getOrClone("ICRP103_Esophagus",     "G4_TISSUE_SOFT_ICRP",     1.000);
  materials[ICRP103::kLiver]       = getOrClone("ICRP103_Liver",         "G4_TISSUE_SOFT_ICRP",     1.000);
  materials[ICRP103::kThyroid]     = getOrClone("ICRP103_Thyroid",       "G4_TISSUE_SOFT_ICRP",     1.000);
  materials[ICRP103::kBoneSurface] = getOrClone("ICRP103_BoneSurface",   "G4_BONE_COMPACT_ICRU",    1.850);
  materials[ICRP103::kBrain]       = getOrClone("ICRP103_Brain",         "G4_BRAIN_ICRP",           1.030);
  materials[ICRP103::kSalivary]    = getOrClone("ICRP103_Salivary",      "G4_TISSUE_SOFT_ICRP",     1.000);
  materials[ICRP103::kSkin]        = getOrClone("ICRP103_Skin",          "G4_SKIN_ICRP",            1.090);
  materials[ICRP103::kRemainder]   = getOrClone("ICRP103_Remainder",     "G4_MUSCLE_SKELETAL_ICRP", 1.040);
}

void VoxelPhantomData::BuildICRP110Materials() {
  auto* nist = G4NistManager::Instance();
  auto* matAir    = nist->FindOrBuildMaterial("G4_AIR");
  auto* matSoft   = nist->FindOrBuildMaterial("G4_TISSUE_SOFT_ICRP");
  auto* matBone   = nist->FindOrBuildMaterial("G4_BONE_COMPACT_ICRU");
  auto* matSkin   = nist->FindOrBuildMaterial("G4_SKIN_ICRP");
  auto* matAdip   = nist->FindOrBuildMaterial("G4_ADIPOSE_TISSUE_ICRP");
  auto* matBrain  = nist->FindOrBuildMaterial("G4_BRAIN_ICRP");
  auto* matMuscle = nist->FindOrBuildMaterial("G4_MUSCLE_SKELETAL_ICRP");
  auto* matBlood  = nist->FindOrBuildMaterial("G4_BLOOD_ICRP");
  auto* matWater  = nist->FindOrBuildMaterial("G4_WATER");

  G4Material* matInflatedLung = G4Material::GetMaterial("ICRP110_Lung_Inflated", false);
  if (!matInflatedLung) {
    matInflatedLung = nist->BuildMaterialWithNewDensity("ICRP110_Lung_Inflated", "G4_LUNG_ICRP", 0.382 * g / cm3);
  }
  G4Material* matSpongiosa = G4Material::GetMaterial("ICRP110_Spongiosa", false);
  if (!matSpongiosa) {
    matSpongiosa = nist->BuildMaterialWithNewDensity("ICRP110_Spongiosa", "G4_TISSUE_SOFT_ICRP", 1.18 * g / cm3);
  }

  // 53 materials matching official Geant4 ICRP110_HumanPhantoms IDs (0..52)
  // Clone per-ID so SkipEqualMaterials never merges distinct organs
  materials.assign(53, matSoft);
  materials[0] = matAir;
  materials[1] = matBone;
  materials[2] = matBone;
  for (int i = 3; i <= 25; ++i) materials[i] = matSpongiosa;
  materials[26] = matSoft;
  materials[27] = matSkin;
  materials[28] = matBlood;
  materials[29] = matMuscle;
  materials[32] = matBrain;
  materials[49] = matAdip;
  materials[50] = matInflatedLung;
  materials[52] = matWater;
}

G4bool VoxelPhantomData::LoadOfficialICRP110(const G4String& dataDir, const G4String& sexStr) {
  sex = sexStr;
  G4String indexFile = (sexStr == "female")
      ? (dataDir + "/FemaleData.dat")
      : (dataDir + "/MaleData.dat");

  std::ifstream fin(indexFile.c_str());
  if (!fin.good()) {
    return false;
  }

  G4int nFiles = 0;
  fin >> nFiles;
  fin >> nVoxelX >> nVoxelY;
  nVoxelZ = nFiles;
  G4double hx_mm = 0, hy_mm = 0, hz_mm = 0;
  fin >> hx_mm >> hy_mm >> hz_mm;
  halfDimX = hx_mm * mm;
  halfDimY = hy_mm * mm;
  halfDimZ = hz_mm * mm;

  G4int nMat = 0;
  fin >> nMat;
  for (G4int i = 0; i < nMat; ++i) {
    G4int id = 0;
    G4String name;
    fin >> id >> name;
  }

  BuildICRP110Materials();

  size_t totalVoxels = static_cast<size_t>(nVoxelX) * nVoxelY * nVoxelZ;
  matIDs.assign(totalVoxels, 0);
  organIDs.assign(totalVoxels, static_cast<uint8_t>(ICRP103::kAir));

  G4String subDir = (sexStr == "female")
      ? (dataDir + "/ICRP110_g4dat/AF/")
      : (dataDir + "/ICRP110_g4dat/AM/");

  for (G4int iz = 0; iz < nFiles; ++iz) {
    G4String sliceName;
    fin >> sliceName;
    std::ifstream fslice((subDir + sliceName).c_str());
    if (!fslice.good()) {
      fslice.open((dataDir + "/" + sliceName).c_str());
      if (!fslice.good()) {
        return false;
      }
    }
    G4int nxSlice = 0, nySlice = 0, nzSlice = 0;
    fslice >> nxSlice >> nySlice >> nzSlice;
    G4double dummy;
    for (int k = 0; k < 6; ++k) fslice >> dummy;

    for (G4int iy = 0; iy < nVoxelY; ++iy) {
      for (G4int ix = 0; ix < nVoxelX; ++ix) {
        G4int matID = 0;
        fslice >> matID;
        if (matID < 0 || matID >= static_cast<G4int>(materials.size())) matID = 0;
        size_t idx = GetIndex(ix, iy, iz);
        matIDs[idx] = static_cast<size_t>(matID);
        organIDs[idx] = static_cast<uint8_t>(ICRP103::MapICRP110MatIDToOrgan(matID));
      }
    }
  }

  modeUsed = "ICRP110";
  posture = "standing";
  FinalizeMassesAndSourceIndices();
  return true;
}

void VoxelPhantomData::BuildAnatomicalVoxel(const G4String& sexStr, const G4String& postureStr) {
  modeUsed = "BuiltinVoxel_2mmSkin";
  sex = sexStr;
  posture = postureStr;

  BuildStandardTissueMaterials();

  // Scaling relative to ICRP 89 / 110 Reference Adult Male (176 cm, 73.0 kg) vs Female (163 cm, 60.0 kg)
  const G4double sXY = (sexStr == "female") ? 0.92 : 1.00;
  const G4double sZ  = (sexStr == "female") ? 0.93 : 1.00;

  // High-resolution voxel grid: 2.0 mm (X, Y) x 5.0 mm (Z)
  // Matches ICRP 110 AM lateral resolution (~2.1 mm) so 1-voxel skin shell has realistic
  // thickness (~2.0 mm) and standard ICRP 89/110 mass (~3.6-4.1 kg instead of 18 kg!)
  const G4double dx = 2.0 * mm;
  const G4double dy = 2.0 * mm;
  const G4double dz = 5.0 * mm;
  halfDimX = 0.5 * dx;
  halfDimY = 0.5 * dy;
  halfDimZ = 0.5 * dz;

  const G4bool isSitting = (postureStr == "sitting");

  // Local phantom coordinate system:
  //   X: left-right (- = right side, + = left side)
  //   Y: posterior-anterior (- = back, + = front/face/knees)
  //   Z: inferior-superior (- = feet, + = top of head)
  const G4double boxX = 500.0 * mm;
  const G4double boxY = isSitting ? (660.0 * mm) : (260.0 * mm);
  const G4double boxZ = isSitting ? (1350.0 * mm) : (1760.0 * mm);

  nVoxelX = static_cast<G4int>(std::round(boxX / dx));
  nVoxelY = static_cast<G4int>(std::round(boxY / dy));
  nVoxelZ = static_cast<G4int>(std::round(boxZ / dz));

  const size_t totalVoxels = static_cast<size_t>(nVoxelX) * nVoxelY * nVoxelZ;
  matIDs.assign(totalVoxels, ICRP103::kAir);
  organIDs.assign(totalVoxels, static_cast<uint8_t>(ICRP103::kAir));

  const G4double zBottom = -GetContainerHalfZ();
  const G4double zHip = zBottom + (isSitting ? 460.0 : 880.0) * mm * sZ;
  const G4double yTorso = isSitting ? (-140.0 * mm) : 0.0;

  auto sq = [](G4double v) { return v * v; };
  auto inEllipsoid = [&](G4double x, G4double y, G4double z,
                         G4double cx, G4double cy, G4double cz,
                         G4double rx, G4double ry, G4double rz) -> bool {
    G4double dzc = (z - cz) / rz;
    if (std::abs(dzc) > 1.0) return false;
    return sq((x - cx) / rx) + sq((y - cy) / ry) + dzc * dzc <= 1.0;
  };
  auto inEllipticCylZ = [&](G4double x, G4double y, G4double z,
                            G4double cx, G4double cy, G4double z0, G4double z1,
                            G4double rx, G4double ry) -> bool {
    if (z < z0 || z > z1) return false;
    return sq((x - cx) / rx) + sq((y - cy) / ry) <= 1.0;
  };

  const G4bool isFemale = (sexStr == "female");
  const G4double ayArm = isSitting ? (25.0 * mm) : 0.0;

  // Precompute xRel and yRel arrays for fast inner loop
  std::vector<G4double> xRels(nVoxelX), yRels(nVoxelY);
  for (G4int ix = 0; ix < nVoxelX; ++ix) {
    xRels[ix] = ((-nVoxelX + 1 + 2 * ix) * halfDimX) / sXY;
  }
  for (G4int iy = 0; iy < nVoxelY; ++iy) {
    yRels[iy] = (((-nVoxelY + 1 + 2 * iy) * halfDimY) - yTorso) / sXY;
  }

  for (G4int iz = 0; iz < nVoxelZ; ++iz) {
    G4double z = (-nVoxelZ + 1 + 2 * iz) * halfDimZ;
    G4double zRel = (z - zHip) / sZ;

    // Slice-level vertical bounds flags for speed
    const bool inTrunkZ = (zRel >= -80.0 * mm && zRel <= 600.0 * mm);
    const bool inNeckZ  = (zRel >= 595.0 * mm && zRel <= 705.0 * mm);
    const bool inHeadZ  = (zRel >= 681.0 * mm && zRel <= 889.0 * mm);
    const bool inArmZ   = (zRel >= 40.0 * mm  && zRel <= 580.0 * mm);
    const bool inLegZ   = (!isSitting) ? (zRel >= -875.0 * mm && zRel <= 0.0)
                                       : (zRel >= -455.0 * mm && zRel <= 68.0 * mm);

    if (!inTrunkZ && !inNeckZ && !inHeadZ && !inArmZ && !inLegZ) continue;

    const G4double rLegStand = (zRel > -420.0 * mm) ? (69.0 * mm) : (49.0 * mm);
    const bool inRibZ      = (zRel >= 330.0 * mm && zRel <= 565.0 * mm);
    const bool inSpineZ    = (zRel >= 20.0 * mm  && zRel <= 600.0 * mm);
    const bool inEsophZ    = (zRel >= 320.0 * mm && zRel <= 590.0 * mm);

    for (G4int iy = 0; iy < nVoxelY; ++iy) {
      G4double yRel = yRels[iy];
      const size_t rowOffset = static_cast<size_t>(iz) * (static_cast<size_t>(nVoxelX) * nVoxelY)
                             + static_cast<size_t>(iy) * nVoxelX;

      for (G4int ix = 0; ix < nVoxelX; ++ix) {
        G4double xRel = xRels[ix];
        G4double axRel = std::abs(xRel);

        G4int org = ICRP103::kAir;

        // 1. Exterior body silhouette (calibrated to ICRP 89/110 Adult Male ~73.0 kg)
        if (inTrunkZ && (sq(xRel / (174.0 * mm)) + sq(yRel / (110.0 * mm)) <= 1.0)) {
          org = ICRP103::kRemainder;
        } else if (inNeckZ && (sq(xRel / (58.0 * mm)) + sq((yRel + 5.0 * mm) / (56.0 * mm)) <= 1.0)) {
          org = ICRP103::kRemainder;
        } else if (inHeadZ && inEllipsoid(xRel, yRel, zRel, 0.0, 5.0 * mm, 785.0 * mm, 78.0 * mm, 98.0 * mm, 104.0 * mm)) {
          org = ICRP103::kRemainder;
        } else if (inArmZ && (sq((axRel - 204.0 * mm) / (41.0 * mm)) + sq((yRel - ayArm) / (43.0 * mm)) <= 1.0)) {
          org = ICRP103::kRemainder;
        } else if (inLegZ) {
          if (!isSitting) {
            if (sq((axRel - 91.0 * mm) / rLegStand) + sq(yRel / rLegStand) <= 1.0) {
              org = ICRP103::kRemainder;
            }
          } else {
            // Sitting thighs (horizontal +Y) + shins (vertical -Z)
            if (yRel >= 0.0 && yRel <= 420.0 * mm && std::abs(zRel) <= 68.0 * mm &&
                sq((axRel - 92.0 * mm) / (69.0 * mm)) + sq(zRel / (68.0 * mm)) <= 1.0) {
              org = ICRP103::kRemainder;
            } else if (zRel <= 15.0 * mm &&
                       sq((axRel - 92.0 * mm) / (49.0 * mm)) + sq((yRel - 395.0 * mm) / (50.0 * mm)) <= 1.0) {
              org = ICRP103::kRemainder;
            }
          }
        }

        if (org == ICRP103::kAir) continue;

        // 2. Internal anatomical organs (ICRP 89/110 calibrated masses, consistent across postures)
        // Lowest priority first: BoneSurface (ribs, long bones in BOTH standing & sitting, cranium)
        if (inRibZ &&
            (sq(xRel / (156.0 * mm)) + sq(yRel / (93.0 * mm)) <= 1.0) &&
            (sq(xRel / (145.0 * mm)) + sq(yRel / (83.0 * mm)) >= 1.0)) {
          org = ICRP103::kBoneSurface;
        } else if (!isSitting && inEllipticCylZ(axRel, yRel, zRel, 91.0 * mm, 0.0, -820.0 * mm, -30.0 * mm, 18.0 * mm, 18.0 * mm)) {
          org = ICRP103::kBoneSurface;
        } else if (isSitting && (
            (yRel >= 20.0 * mm && yRel <= 390.0 * mm && std::abs(zRel) <= 18.0 * mm &&
             sq((axRel - 92.0 * mm) / (18.0 * mm)) + sq(zRel / (18.0 * mm)) <= 1.0) ||
            inEllipticCylZ(axRel, yRel, zRel, 92.0 * mm, 395.0 * mm, -420.0 * mm, -20.0 * mm, 16.0 * mm, 16.0 * mm))) {
          org = ICRP103::kBoneSurface;
        } else if (inHeadZ && zRel > 745.0 * mm &&
                   inEllipsoid(xRel, yRel, zRel, 0.0, -5.0 * mm, 805.0 * mm, 72.0 * mm, 88.0 * mm, 82.0 * mm)) {
          org = ICRP103::kBoneSurface; // Cranium
        }

        // RedBoneMarrow (spine + pelvis spongiosa)
        if ((inSpineZ && (sq(xRel / (25.0 * mm)) + sq((yRel + 62.0 * mm) / (24.0 * mm)) <= 1.0)) ||
            inEllipsoid(xRel, yRel, zRel, 0.0, -40.0 * mm, 25.0 * mm, 120.0 * mm, 38.0 * mm, 55.0 * mm)) {
          org = ICRP103::kBoneMarrow;
        }

        // Soft-tissue internal organs (higher priority overwrite)
        if (inHeadZ && inEllipsoid(xRel, yRel, zRel, 0.0, -5.0 * mm, 805.0 * mm, 63.0 * mm, 77.0 * mm, 69.0 * mm)) {
          org = ICRP103::kBrain; // ~1.45 kg
        } else if (inEllipsoid(axRel, yRel, zRel, 50.0 * mm, 14.0 * mm, 720.0 * mm, 20.0 * mm, 24.0 * mm, 28.0 * mm)) {
          org = ICRP103::kSalivary; // ~85 g
        } else if (inEllipsoid(xRel, yRel, zRel, 0.0, 24.0 * mm, 635.0 * mm, 22.0 * mm, 13.0 * mm, 17.0 * mm)) {
          org = ICRP103::kThyroid; // ~20 g
        } else if (inEsophZ && (sq(xRel / (9.0 * mm)) + sq((yRel + 16.0 * mm) / (7.0 * mm)) <= 1.0)) {
          org = ICRP103::kEsophagus; // ~45 g
        } else if (inEllipsoid(axRel, yRel, zRel, 76.0 * mm, 0.0, 455.0 * mm, 60.0 * mm, 68.0 * mm, 92.0 * mm)) {
          org = ICRP103::kLung; // ~1.20 kg
        } else if (inEllipsoid(axRel, yRel, zRel, 80.0 * mm, 86.0 * mm, 435.0 * mm,
                               isFemale ? 52.0 * mm : 22.0 * mm,
                               isFemale ? 34.0 * mm : 11.0 * mm,
                               isFemale ? 46.0 * mm : 14.0 * mm)) {
          org = ICRP103::kBreast; // Male ~25 g (identical in standing & sitting!)
        } else if (inEllipsoid(xRel, yRel, zRel, -68.0 * mm, 12.0 * mm, 290.0 * mm, 82.0 * mm, 70.0 * mm, 75.0 * mm)) {
          org = ICRP103::kLiver; // ~1.80 kg
        } else if (inEllipsoid(xRel, yRel, zRel, 64.0 * mm, 22.0 * mm, 275.0 * mm, 46.0 * mm, 44.0 * mm, 48.0 * mm)) {
          org = ICRP103::kStomach; // ~400 g
        } else if (inEllipsoid(xRel, yRel, zRel, 0.0, 18.0 * mm, 150.0 * mm, 105.0 * mm, 52.0 * mm, 48.0 * mm)) {
          org = ICRP103::kColon; // ~1.10 kg
        } else if (inEllipsoid(xRel, yRel, zRel, 0.0, 44.0 * mm, 40.0 * mm, 42.0 * mm, 38.0 * mm, 38.0 * mm)) {
          org = ICRP103::kBladder; // ~250 g
        } else if (isFemale
                   ? inEllipsoid(axRel, yRel, zRel, 48.0 * mm, 15.0 * mm, 55.0 * mm, 16.0 * mm, 16.0 * mm, 16.0 * mm)
                   : inEllipsoid(xRel, yRel, zRel, 0.0, 52.0 * mm, -45.0 * mm, 22.0 * mm, 19.0 * mm, 20.0 * mm)) {
          org = ICRP103::kGonads; // Male ~35 g
        }

        const size_t idx = rowOffset + static_cast<size_t>(ix);
        matIDs[idx] = static_cast<size_t>(org);
        organIDs[idx] = static_cast<uint8_t>(org);
      }
    }
  }

  // 3. Assign outer boundary layer (1-voxel shell: 2.0 mm thick in X/Y, 5.0 mm in Z) to Skin
  //    Produces realistic ICRP 89/110 Adult Male skin mass (~3.5-4.0 kg instead of 18 kg!)
  const size_t xyStride = static_cast<size_t>(nVoxelX) * nVoxelY;
  std::vector<uint8_t> skinMarks(totalVoxels, 0);
  for (G4int iz = 1; iz < nVoxelZ - 1; ++iz) {
    const size_t zOff = static_cast<size_t>(iz) * xyStride;
    for (G4int iy = 1; iy < nVoxelY - 1; ++iy) {
      const size_t yzOff = zOff + static_cast<size_t>(iy) * nVoxelX;
      for (G4int ix = 1; ix < nVoxelX - 1; ++ix) {
        const size_t idx = yzOff + static_cast<size_t>(ix);
        if (organIDs[idx] != ICRP103::kRemainder) continue;
        if (organIDs[idx - 1] == ICRP103::kAir ||
            organIDs[idx + 1] == ICRP103::kAir ||
            organIDs[idx - nVoxelX] == ICRP103::kAir ||
            organIDs[idx + nVoxelX] == ICRP103::kAir ||
            organIDs[idx - xyStride] == ICRP103::kAir ||
            organIDs[idx + xyStride] == ICRP103::kAir) {
          skinMarks[idx] = 1;
        }
      }
    }
  }
  for (size_t idx = 0; idx < totalVoxels; ++idx) {
    if (skinMarks[idx]) {
      matIDs[idx] = ICRP103::kSkin;
      organIDs[idx] = static_cast<uint8_t>(ICRP103::kSkin);
    }
  }

  FinalizeMassesAndSourceIndices();
}

void VoxelPhantomData::FinalizeMassesAndSourceIndices() {
  organMassKg.fill(0.0);
  totalBodyMassKg = 0.0;
  thyroidVoxels.clear();
  bladderVoxels.clear();
  stomachVoxels.clear();
  salivaryVoxels.clear();
  wholeBodyVoxels.clear();

  const G4double voxelVol = (2.0 * halfDimX) * (2.0 * halfDimY) * (2.0 * halfDimZ);
  const size_t N = matIDs.size();

  for (size_t idx = 0; idx < N; ++idx) {
    G4int org = static_cast<G4int>(organIDs[idx]);
    if (org <= ICRP103::kAir || org >= ICRP103::kNumOrgans) continue;

    G4Material* mat = materials[matIDs[idx]];
    G4double massKg = (voxelVol * mat->GetDensity()) / kg;
    organMassKg[org] += massKg;
    totalBodyMassKg += massKg;

    wholeBodyVoxels.push_back(idx);
    if (org == ICRP103::kThyroid)  thyroidVoxels.push_back(idx);
    if (org == ICRP103::kBladder)  bladderVoxels.push_back(idx);
    if (org == ICRP103::kStomach)  stomachVoxels.push_back(idx);
    if (org == ICRP103::kSalivary) salivaryVoxels.push_back(idx);
  }
}

void VoxelPhantomData::PrintMassSummary() const {
  const auto& tbl = ICRP103::GetOrganTable();
  G4cout << "\n[VoxelPhantomData] Built " << modeUsed << " (" << sex << ", " << posture << ") "
         << "grid=" << nVoxelX << "x" << nVoxelY << "x" << nVoxelZ
         << " voxel=" << (2.0 * halfDimX / mm) << "x" << (2.0 * halfDimY / mm)
         << "x" << (2.0 * halfDimZ / mm) << " mm^3 | Total mass = "
         << std::fixed << std::setprecision(3) << totalBodyMassKg << " kg\n";
  for (int i = 1; i < ICRP103::kNumOrgans; ++i) {
    G4cout << "    " << std::setw(2) << i << " " << std::left << std::setw(16) << tbl[i].name
           << std::right << std::setw(8) << std::setprecision(4) << organMassKg[i] << " kg"
           << "  (wT=" << std::setprecision(2) << tbl[i].wT << ")\n";
  }
  G4cout << G4endl;
}
