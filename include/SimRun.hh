#ifndef SIMRUN_HH
#define SIMRUN_HH

#include "ICRP103Organs.hh"
#include "G4Run.hh"
#include "G4Types.hh"

#include <array>

class SimRun : public G4Run {
public:
  SimRun() {
    fOrganEdep.fill(0.0);
    fOrganEdep2.fill(0.0);
    fOrganTle.fill(0.0);
    fOrganTle2.fill(0.0);
    fDetKAir.fill(0.0);
    fDetKAir2.fill(0.0);
    fDetHStar.fill(0.0);
    fDetHStar2.fill(0.0);
    fDetEIso.fill(0.0);
    fDetEIso2.fill(0.0);
    fDetHits.fill(0);
  }
  ~SimRun() override = default;

  // Room mode: Analog Edep event accumulation
  void AddEventOrganEdep(const std::array<G4double, ICRP103::kNumOrgans>& evEdep,
                         G4double evEffDoseTerm) {
    for (int i = 0; i < ICRP103::kNumOrgans; ++i) {
      if (evEdep[i] > 0.0) {
        fOrganEdep[i]  += evEdep[i];
        fOrganEdep2[i] += evEdep[i] * evEdep[i];
      }
    }
    if (evEffDoseTerm > 0.0) {
      fEffDoseSum  += evEffDoseTerm;
      fEffDoseSum2 += evEffDoseTerm * evEffDoseTerm;
      fTargetHitEvents++;
    }
  }

  // Room mode: Track-Length Kerma Estimator (TLE) event accumulation
  void AddEventOrganTle(const std::array<G4double, ICRP103::kNumOrgans>& evTle,
                        G4double evEffTleTerm) {
    for (int i = 0; i < ICRP103::kNumOrgans; ++i) {
      if (evTle[i] > 0.0) {
        fOrganTle[i]  += evTle[i];
        fOrganTle2[i] += evTle[i] * evTle[i];
      }
    }
    if (evEffTleTerm > 0.0) {
      fTleEffDoseSum  += evEffTleTerm;
      fTleEffDoseSum2 += evEffTleTerm * evEffTleTerm;
      fTargetTleEvents++;
    }
  }

  // K-gamma mode accumulators
  void AddKGammaEvent(G4double kAir, G4double hStar10, G4double tissueEdep) {
    if (kAir > 0.0) {
      fKAirSum  += kAir;
      fKAirSum2 += kAir * kAir;
      fKGammaCrossings++;
    }
    if (hStar10 > 0.0) {
      fHStarSum  += hStar10;
      fHStarSum2 += hStar10 * hStar10;
    }
    if (tissueEdep > 0.0) {
      fTissueShellEdep  += tissueEdep;
      fTissueShellEdep2 += tissueEdep * tissueEdep;
    }
  }

  // Decoupled mode accumulators (6 spherical air detectors)
  void AddDecoupledEvent(const std::array<G4double, 6>& kAir,
                         const std::array<G4double, 6>& hStar,
                         const std::array<G4double, 6>& eIso) {
    for (int d = 0; d < 6; ++d) {
      if (kAir[d] > 0.0) {
        fDetKAir[d]   += kAir[d];
        fDetKAir2[d]  += kAir[d] * kAir[d];
        fDetHStar[d]  += hStar[d];
        fDetHStar2[d] += hStar[d] * hStar[d];
        fDetEIso[d]   += eIso[d];
        fDetEIso2[d]  += eIso[d] * eIso[d];
        fDetHits[d]++;
      }
    }
  }

  void Merge(const G4Run* aRun) override {
    const auto* local = static_cast<const SimRun*>(aRun);
    for (int i = 0; i < ICRP103::kNumOrgans; ++i) {
      fOrganEdep[i]  += local->fOrganEdep[i];
      fOrganEdep2[i] += local->fOrganEdep2[i];
      fOrganTle[i]   += local->fOrganTle[i];
      fOrganTle2[i]  += local->fOrganTle2[i];
    }
    for (int d = 0; d < 6; ++d) {
      fDetKAir[d]   += local->fDetKAir[d];
      fDetKAir2[d]  += local->fDetKAir2[d];
      fDetHStar[d]  += local->fDetHStar[d];
      fDetHStar2[d] += local->fDetHStar2[d];
      fDetEIso[d]   += local->fDetEIso[d];
      fDetEIso2[d]  += local->fDetEIso2[d];
      fDetHits[d]   += local->fDetHits[d];
    }
    fEffDoseSum       += local->fEffDoseSum;
    fEffDoseSum2      += local->fEffDoseSum2;
    fTargetHitEvents  += local->fTargetHitEvents;

    fTleEffDoseSum    += local->fTleEffDoseSum;
    fTleEffDoseSum2   += local->fTleEffDoseSum2;
    fTargetTleEvents  += local->fTargetTleEvents;

    fKAirSum          += local->fKAirSum;
    fKAirSum2         += local->fKAirSum2;
    fHStarSum         += local->fHStarSum;
    fHStarSum2        += local->fHStarSum2;
    fTissueShellEdep  += local->fTissueShellEdep;
    fTissueShellEdep2 += local->fTissueShellEdep2;
    fKGammaCrossings  += local->fKGammaCrossings;

    G4Run::Merge(aRun);
  }

  const std::array<G4double, ICRP103::kNumOrgans>& GetOrganEdep() const { return fOrganEdep; }
  const std::array<G4double, ICRP103::kNumOrgans>& GetOrganEdep2() const { return fOrganEdep2; }
  const std::array<G4double, ICRP103::kNumOrgans>& GetOrganTle() const { return fOrganTle; }
  const std::array<G4double, ICRP103::kNumOrgans>& GetOrganTle2() const { return fOrganTle2; }
  G4double GetEffDoseSum() const { return fEffDoseSum; }
  G4double GetEffDoseSum2() const { return fEffDoseSum2; }
  G4long   GetTargetHitEvents() const { return fTargetHitEvents; }
  G4double GetTleEffDoseSum() const { return fTleEffDoseSum; }
  G4double GetTleEffDoseSum2() const { return fTleEffDoseSum2; }
  G4long   GetTargetTleEvents() const { return fTargetTleEvents; }

  G4double GetKAirSum() const { return fKAirSum; }
  G4double GetKAirSum2() const { return fKAirSum2; }
  G4double GetHStarSum() const { return fHStarSum; }
  G4double GetHStarSum2() const { return fHStarSum2; }
  G4double GetTissueShellEdep() const { return fTissueShellEdep; }
  G4double GetTissueShellEdep2() const { return fTissueShellEdep2; }
  G4long   GetKGammaCrossings() const { return fKGammaCrossings; }

  const std::array<G4double, 6>& GetDetKAir() const { return fDetKAir; }
  const std::array<G4double, 6>& GetDetKAir2() const { return fDetKAir2; }
  const std::array<G4double, 6>& GetDetHStar() const { return fDetHStar; }
  const std::array<G4double, 6>& GetDetHStar2() const { return fDetHStar2; }
  const std::array<G4double, 6>& GetDetEIso() const { return fDetEIso; }
  const std::array<G4double, 6>& GetDetEIso2() const { return fDetEIso2; }
  const std::array<G4long, 6>&   GetDetHits() const { return fDetHits; }

private:
  std::array<G4double, ICRP103::kNumOrgans> fOrganEdep{};
  std::array<G4double, ICRP103::kNumOrgans> fOrganEdep2{};
  std::array<G4double, ICRP103::kNumOrgans> fOrganTle{};
  std::array<G4double, ICRP103::kNumOrgans> fOrganTle2{};
  std::array<G4double, 6> fDetKAir{};
  std::array<G4double, 6> fDetKAir2{};
  std::array<G4double, 6> fDetHStar{};
  std::array<G4double, 6> fDetHStar2{};
  std::array<G4double, 6> fDetEIso{};
  std::array<G4double, 6> fDetEIso2{};
  std::array<G4long, 6>   fDetHits{};
  G4double fEffDoseSum      = 0.0;
  G4double fEffDoseSum2     = 0.0;
  G4long   fTargetHitEvents = 0;
  G4double fTleEffDoseSum   = 0.0;
  G4double fTleEffDoseSum2  = 0.0;
  G4long   fTargetTleEvents = 0;

  G4double fKAirSum          = 0.0;
  G4double fKAirSum2         = 0.0;
  G4double fHStarSum         = 0.0;
  G4double fHStarSum2        = 0.0;
  G4double fTissueShellEdep  = 0.0;
  G4double fTissueShellEdep2 = 0.0;
  G4long   fKGammaCrossings  = 0;
};

#endif
