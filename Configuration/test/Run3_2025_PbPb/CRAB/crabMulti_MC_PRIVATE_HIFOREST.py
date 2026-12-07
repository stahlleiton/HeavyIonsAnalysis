from CRABAPI.RawCommand import crabCommand
from CRABClient.UserUtilities import config
from CRABClient.ClientExceptions import ClientException
from http.client import HTTPException

config = config()
config.section_('General')
date = '2026_08_26'
config.General.workArea = 'crab_projects/'+date+'/MC'
config.General.transferOutputs = True
config.General.transferLogs = False
config.section_('JobType')
config.JobType.pluginName = 'Analysis'
config.JobType.psetName = '../forest_miniAOD_ParticleTransformer_run3_MC_PRIVATE.py'
config.JobType.inputFiles = ['../phoEleReg_Run3_2025_PbPb.db']
config.section_('Data')
config.Data.outLFNDirBase = '/store/group/phys_heavyions/anstahll/hintt/Run3_2025_PbPb/HiForest/'+date+'/MC'
config.Data.publication = False
config.Data.inputDBS = 'phys03'
config.section_('Site')
config.Site.storageSite = 'T2_CH_CERN'
config.Data.ignoreLocality = True
config.Site.whitelist = ['T1_US_*', 'T1_IT_*', 'T1_FR_*', 'T1_DE_*', 'T1_UK_*', 'T1_ES_*',
                         'T2_US_*', 'T2_IT_*', 'T2_FR_*', 'T2_DE_*', 'T2_UK_*', 'T2_ES_*', 'T2_CH_*']

dataMap = {}

dataMap["QCDToMu_PT5_PYTHIA8_Hydjet"] = { "PD": "/PYTHIA8_2025Run3/cmst3-QCDToMu_PT5_PYTHIA8_Hydjet_5p36TeV_TuneCP5_2025Run3_RECO_2026_11_24-bc350961656edd3d414d53a819718420/USER", "Units": 100, "Memory": 2999, "RunTime": 2749 }
dataMap["QCDToPho_PYTHIA8_Hydjet"] = { "PD": "/PYTHIA8_2025Run3/cmst3-QCDToPho_PYTHIA8_Hydjet_5p36TeV_TuneCP5_2025Run3_RECO_2026_11_24-bc350961656edd3d414d53a819718420/USER", "Units": 100, "Memory": 2999, "RunTime": 2749 }


## Submit PDs
for key, val in dataMap.items():
    config.General.requestName = f'HiForest_{key}_5p36TeV_TuneCP5_2025Run3_'+date
    config.Data.inputDataset = val["PD"]
    config.Data.unitsPerJob = val["Units"]
    config.Data.splitting = val['Split'] if "Split" in val else 'LumiBased'
    config.JobType.maxMemoryMB = val["Memory"]
    config.JobType.maxJobRuntimeMin = val["RunTime"]
    config.Data.outputDatasetTag = config.General.requestName
    config.Data.allowNonValidInputDataset = val["PRODUCTION"] if "PRODUCTION" in val else False
    config.Data.totalUnits = val["MaxUnits"] if "MaxUnits" in val else 10000000000
    try:
        crabCommand('submit', config = config, dryrun=False)
    except HTTPException as hte:
        print("Failed submitting task: %s" % (hte.headers))
    except ClientException as cle:
        print("Failed submitting task: %s" % (cle))
