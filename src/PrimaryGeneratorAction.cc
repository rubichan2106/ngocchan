#include "PrimaryGeneratorAction.hh"
#include "DetectorConstruction.hh"
#include "I131Spectrum.hh"

#include "G4ParticleGun.hh"
#include "G4Gamma.hh"
#include "G4Event.hh"
#include "G4SystemOfUnits.hh"
#include "Randomize.hh"

#include <cmath>

// Default DTC post-thyroidectomy organ-weighted I-131 distribution (time-averaged 0-48 h):
// 15% thyroid remnant, 15% urinary bladder, 5% stomach, 5% salivary glands, 60% whole-body remainder
std::atomic<G4double> SourceOrganWeights::thyroid{0.15};
std::atomic<G4double> SourceOrganWeights::bladder{0.15};
std::atomic<G4double> SourceOrganWeights::stomach{0.05};
std::atomic<G4double> SourceOrganWeights::salivary{0.05};
std::atomic<G4double> SourceOrganWeights::wholeBody{0.60};

PrimaryGeneratorAction::PrimaryGeneratorAction(const DetectorConstruction* det)
  : fDetector(det)
{
  fGun = new G4ParticleGun(1);
  fGun->SetParticleDefinition(G4Gamma::GammaDefinition());
}

PrimaryGeneratorAction::~PrimaryGeneratorAction() {
  delete fGun;
}

void PrimaryGeneratorAction::GeneratePrimaries(G4Event* event) {
  // 1) Sample photon energy from COMPLETE ICRP 107 I-131 spectrum (exact intensities)
  G4double energy = I131Data::SamplePhotonEnergy();
  fGun->SetParticleEnergy(energy);

  // 2) Isotropic emission direction over 4*pi
  G4double cosTheta = 2.0 * G4UniformRand() - 1.0;
  G4double sinTheta = std::sqrt(std::max(0.0, 1.0 - cosTheta * cosTheta));
  G4double phi      = CLHEP::twopi * G4UniformRand();
  fGun->SetParticleMomentumDirection(G4ThreeVector(sinTheta * std::cos(phi),
                                                   sinTheta * std::sin(phi),
                                                   cosTheta));

  // 3) Sample emission position
  if (fDetector->GetSimMode() == "kgamma") {
    fGun->SetParticlePosition(G4ThreeVector(0.0, 0.0, 0.0));
  } else if (fDetector->GetSimMode() == "decoupled") {
    // Uniform sampling inside thyroid-equivalent ellipsoid (x/a)^2 + (y/b)^2 + (z/c)^2 <= 1
    const G4ThreeVector& semi = fDetector->GetThyroidSemiAxes();
    G4double ux, uy, uz;
    do {
      ux = 2.0 * G4UniformRand() - 1.0;
      uy = 2.0 * G4UniformRand() - 1.0;
      uz = 2.0 * G4UniformRand() - 1.0;
    } while (ux * ux + uy * uy + uz * uz > 1.0);
    G4ThreeVector pos = fDetector->GetThyroidSourcePos()
                      + G4ThreeVector(ux * semi.x(), uy * semi.y(), uz * semi.z());
    fGun->SetParticlePosition(pos);
  } else {
    const auto* src = fDetector->GetSourcePhantomData();
    if (!src || src->wholeBodyVoxels.empty()) {
      fGun->SetParticlePosition(fDetector->GetSourceTranslation());
    } else {
      G4double wTh = std::max(0.0, SourceOrganWeights::thyroid.load());
      G4double wBl = std::max(0.0, SourceOrganWeights::bladder.load());
      G4double wSt = std::max(0.0, SourceOrganWeights::stomach.load());
      G4double wSa = std::max(0.0, SourceOrganWeights::salivary.load());
      G4double wWb = std::max(0.0, SourceOrganWeights::wholeBody.load());

      // Fall back to wholeBody if a specific organ list is empty
      if (src->thyroidVoxels.empty())  { wWb += wTh; wTh = 0.0; }
      if (src->bladderVoxels.empty())  { wWb += wBl; wBl = 0.0; }
      if (src->stomachVoxels.empty())  { wWb += wSt; wSt = 0.0; }
      if (src->salivaryVoxels.empty()) { wWb += wSa; wSa = 0.0; }

      G4double wSum = wTh + wBl + wSt + wSa + wWb;
      if (wSum <= 0.0) { wWb = 1.0; wSum = 1.0; }

      G4double r = G4UniformRand() * wSum;
      const std::vector<size_t>* pool = &src->wholeBodyVoxels;
      if (r < wTh) {
        pool = &src->thyroidVoxels;
      } else if (r < wTh + wBl) {
        pool = &src->bladderVoxels;
      } else if (r < wTh + wBl + wSt) {
        pool = &src->stomachVoxels;
      } else if (r < wTh + wBl + wSt + wSa) {
        pool = &src->salivaryVoxels;
      }

      size_t pick = static_cast<size_t>(G4UniformRand() * static_cast<G4double>(pool->size()));
      if (pick >= pool->size()) pick = pool->size() - 1;

      G4ThreeVector localPos = src->IndexToLocalPos((*pool)[pick], true);
      // Transform local phantom point -> world room point
      G4ThreeVector worldPos = fDetector->GetSourceRotation().inverse() * localPos
                             + fDetector->GetSourceTranslation();
      fGun->SetParticlePosition(worldPos);
    }
  }

  fGun->GeneratePrimaryVertex(event);
}
