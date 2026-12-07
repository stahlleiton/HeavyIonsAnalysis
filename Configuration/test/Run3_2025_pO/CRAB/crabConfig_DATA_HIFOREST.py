from CRABClient.UserUtilities import config

config = config()
config.section_('General')
date = '2026_10_22'
config.General.requestName = f'HiForest_IonPhysics_pORun2025_PromptReco_v1_PHOLEPSKIM_'+date
config.General.workArea = 'crab_projects/'+date+'/DATA/PHOLEP'
config.General.transferOutputs = True
config.General.transferLogs = False
config.section_('JobType')
config.JobType.pluginName = 'Analysis'
config.JobType.psetName = '../forest_miniAOD_ParticleTransformer_run3_DATA.py'
config.JobType.maxMemoryMB = 2999
config.JobType.maxJobRuntimeMin = 360
config.section_('Data')
config.Data.splitting = 'FileBased'
config.Data.unitsPerJob = 1
config.Data.inputDataset = '/IonPhysics/anstahll-IonPhysics_PHOLEP_pORun2025_PromptReco_MINIAOD_2026_08_07-b64d2781e0787b04f1ceccea783eaf3b/USER'
config.Data.lumiMask = '/eos/user/c/cmsdqm/www/CAF/certification/Collisions25pO/pO_golden.json'
config.Data.inputDBS = 'phys03'
config.Data.outLFNDirBase = '/store/group/phys_heavyions/anstahll/CERN/pO2025/HiForest/'+date+'/DATA/PHOLEP'
config.Data.publication = False
config.section_('Site')
config.Site.storageSite = 'T2_CH_CERN'
config.Data.ignoreLocality = True
config.Site.whitelist = ['T1_US_*', 'T1_FR_*', 'T2_US_MIT', 'T2_FR_*', 'T2_ES_*', 'T2_UK_*', 'T2_US_Vanderbilt', 'T2_CH_CERN']
