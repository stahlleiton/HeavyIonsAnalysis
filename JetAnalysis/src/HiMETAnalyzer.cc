#include "FWCore/Framework/interface/Frameworkfwd.h"
#include "FWCore/Framework/interface/one/EDAnalyzer.h"
#include "FWCore/Framework/interface/ConsumesCollector.h"
#include "FWCore/Framework/interface/Event.h"
#include "FWCore/Framework/interface/MakerMacros.h"
#include "FWCore/ParameterSet/interface/ParameterSet.h"
#include "CommonTools/UtilAlgos/interface/TFileService.h"
#include "FWCore/ServiceRegistry/interface/Service.h"
#include "DataFormats/PatCandidates/interface/PackedCandidate.h"
#include "DataFormats/ParticleFlowCandidate/interface/PFCandidate.h"
#include "fastjet/contrib/SoftKiller.hh"

#include "TTree.h"

//
// class declaration
//

class HiMETAnalyzer : public edm::one::EDAnalyzer<> {
public:
  explicit HiMETAnalyzer(const edm::ParameterSet&);
  ~HiMETAnalyzer() override;

  static void fillDescriptions(edm::ConfigurationDescriptions& descriptions);

private:
  void beginJob() override;
  void analyze(const edm::Event&, const edm::EventSetup&) override;
  void endJob() override;

  // ----------member data ---------------------------
  const edm::EDGetTokenT<reco::CandidateView> pfCandidateToken_;
  const double skRadius_;
  const float absEtaMax_;
  const std::vector<double> etaMap_;
  const reco::PFCandidate converter_;

  edm::Service<TFileService> fs_;

  TTree* thi_;

  std::map<std::string, float> met;
};

//
// constructors and destructor
//
HiMETAnalyzer::HiMETAnalyzer(const edm::ParameterSet& iConfig)
    : pfCandidateToken_(consumes<reco::CandidateView>(iConfig.getParameter<edm::InputTag>("pfCandidates"))),
      skRadius_(iConfig.getParameter<double>("sk_radius")),
      absEtaMax_(iConfig.getParameter<double>("absEtaMax")),
      etaMap_(iConfig.getParameter<std::vector<double>>("etaMap")) {};

HiMETAnalyzer::~HiMETAnalyzer() {
  // do anything here that needs to be done at desctruction time
  // (e.g. close files, deallocate resources etc.)
}

//
// member functions
//

// ------------ method called for each event  ------------
void HiMETAnalyzer::analyze(const edm::Event& iEvent, const edm::EventSetup& iSetup) {
  const auto& pfCandidates = iEvent.get(pfCandidateToken_);

  //extract soft killer threshold
  std::map<std::pair<double, double>, float> skThrs;
  for (size_t i = 1; i < etaMap_.size(); i++) {
    auto& skThr = skThrs[{etaMap_[i - 1], etaMap_[i]}];
    std::vector<fastjet::PseudoJet> particles;
    for (const auto& pf : pfCandidates)
      if (pf.eta() >= etaMap_[i - 1] && pf.eta() < etaMap_[i])
        particles.emplace_back(pf.px(), pf.py(), pf.pz(), pf.energy());
    if (not particles.empty()) {
      double pt_threshold;
      std::vector<fastjet::PseudoJet> soft_killed_event;
      fastjet::contrib::SoftKiller soft_killer(etaMap_[i - 1], etaMap_[i], skRadius_, skRadius_);
      soft_killer.apply(particles, soft_killed_event, pt_threshold);
      skThr = pt_threshold;
    }
  }

  // Add MET variables
  for (auto& m : met)
    m.second = 0;
  for (const auto& pf : pfCandidates) {
    if (std::abs(pf.eta()) > absEtaMax_)
      continue;
    met["rawPFMET_sumet"] += pf.pt();
    met["rawPFMET_px"] -= pf.px();
    met["rawPFMET_py"] -= pf.py();
    auto id = converter_.translatePdgIdToType(pf.pdgId());
    if (id>0 && id<4) {
      met["chPFMET_sumet"] += pf.pt();
      met["chPFMET_px"] -= pf.px();
      met["chPFMET_py"] -= pf.py();
    }
    if (std::abs(pf.eta())<2.5) {
      met["cenPFMET_sumet"] += pf.pt();
      met["cenPFMET_px"] -= pf.px();
      met["cenPFMET_py"] -= pf.py();
    }
    double skWgt = 1.;
    for (size_t i = 1; i < etaMap_.size(); i++)
      if (pf.eta() >= etaMap_[i - 1] && pf.eta() < etaMap_[i]) {
        skWgt = pf.pt() > skThrs[{etaMap_[i - 1], etaMap_[i]}];
        break;
      }
    met["skPFMET_sumet"] += skWgt*pf.pt();
    met["skPFMET_px"] -= skWgt*pf.px();
    met["skPFMET_py"] -= skWgt*pf.py();
    if (std::abs(pf.eta())<2.5) {
      met["censkPFMET_sumet"] += skWgt*pf.pt();
      met["censkPFMET_px"] -= skWgt*pf.px();
      met["censkPFMET_py"] -= skWgt*pf.py();
    }
  }

  thi_->Fill();
}

// ------------ method called once each job just before starting event loop  ------------
void HiMETAnalyzer::beginJob() {
  thi_ = fs_->make<TTree>("HiTree", "");

  for (const auto& l : std::vector<std::string>({"raw", "ch", "cen", "sk", "censk"}))
    for (const auto& k : {"sumet", "px", "py"})
      thi_->Branch((l+"PFMET_"+k).c_str(), &(met[l+"PFMET_"+k]), (l+"PFMET_"+k+"/F").c_str());
}

// ------------ method called once each job just after ending the event loop  ------------
void HiMETAnalyzer::endJob() {}

// ------------ method fills 'descriptions' with the allowed parameters for the module  ------------
void HiMETAnalyzer::fillDescriptions(edm::ConfigurationDescriptions& descriptions) {
  edm::ParameterSetDescription desc;
  desc.add<edm::InputTag>("pfCandidates", edm::InputTag("packedPFCandidates"))->setComment("PF candidate input collection");
  desc.add<double>("sk_radius", 0.4)->setComment("Radius for soft killer threshold");
  desc.add<double>("absEtaMax", 5.0);
  desc.add<std::vector<double>>("etaMap", {-5., -4., -3, -2.5, -2.0, -0.8, 0.8, 2.0, 2.5, 3., 4., 5.});
  descriptions.add("hiMETAnalyzer", desc);
}

//define this as a plug-in
DEFINE_FWK_MODULE(HiMETAnalyzer);
