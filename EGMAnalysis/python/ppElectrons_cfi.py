import FWCore.ParameterSet.Config as cms

def loadElectronInfo(process, source = "slimmedElectrons"):
    process.ppElectronTask = cms.Task()

    process.load('RecoEgamma.ElectronIdentification.ElectronMVAValueMapProducer_cfi')
    process.electronMVAValueMapProducer.src = source
    process.ppElectronTask.add(process.electronMVAValueMapProducer)

    process.load('RecoEgamma.ElectronIdentification.egmGsfElectronIDs_cff')
    process.egmGsfElectronIDs.physicsObjectSrc = source
    process.ppElectronTask.add(process.egmGsfElectronIDs)

    electron_ids = [
        'RecoEgamma.ElectronIdentification.Identification.cutBasedElectronID_Winter22_122X_V1_cff',
        'RecoEgamma.ElectronIdentification.Identification.mvaElectronID_RunIIIWinter22_noIso_V1_cff',
        'RecoEgamma.ElectronIdentification.Identification.mvaElectronID_RunIIIWinter22_iso_V1_cff',
    ]
    from PhysicsTools.SelectorUtils.tools.vid_id_tools import setupAllVIDIdsInModule, setupVIDElectronSelection
    for idmod in electron_ids:
        setupAllVIDIdsInModule(process,idmod,setupVIDElectronSelection,None,False,process.ppElectronTask)

    process.ppElectrons = cms.EDProducer("PATElectronUserDataEmbedder",
        src = cms.InputTag(source),
        userFloats = cms.PSet(
            ppMVAIso = cms.InputTag("electronMVAValueMapProducer:ElectronMVAEstimatorRun2RunIIIWinter22IsoV1Values"),
            ppMVAId = cms.InputTag("electronMVAValueMapProducer:ElectronMVAEstimatorRun2RunIIIWinter22NoIsoV1Values"),
        ),
        userIntFromBools = cms.PSet(
            ppMVAIsoWP90 = cms.InputTag("egmGsfElectronIDs:mvaEleID-RunIIIWinter22-iso-V1-wp90"),
            ppMVAIsoWP80 = cms.InputTag("egmGsfElectronIDs:mvaEleID-RunIIIWinter22-iso-V1-wp80"),
            ppMVAIdWP90 = cms.InputTag("egmGsfElectronIDs:mvaEleID-RunIIIWinter22-noIso-V1-wp90"),
            ppMVAIdWP80 = cms.InputTag("egmGsfElectronIDs:mvaEleID-RunIIIWinter22-noIso-V1-wp80"),
            ppCutIdWP95 = cms.InputTag("egmGsfElectronIDs:cutBasedElectronID-RunIIIWinter22-V1-veto"),
            ppCutIdWP90 = cms.InputTag("egmGsfElectronIDs:cutBasedElectronID-RunIIIWinter22-V1-loose"),
            ppCutIdWP85 = cms.InputTag("egmGsfElectronIDs:cutBasedElectronID-RunIIIWinter22-V1-medium"),
            ppCutIdWP80 = cms.InputTag("egmGsfElectronIDs:cutBasedElectronID-RunIIIWinter22-V1-tight"),
        ),
    )
    process.ppElectronTask.add(process.ppElectrons)
    process.ppElectronSeq = cms.Sequence(process.ppElectronTask)

    return process
