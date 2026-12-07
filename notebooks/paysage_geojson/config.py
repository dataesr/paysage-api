#Fichiers
FICHIER_CARTE = './carte.json'
FICHIER_CARTE_UPDATE = 'carte_update.json'

#api data.gouv où se trouve les contours administratifs
API_DATA_GOUV = "https://www.data.gouv.fr/api/1/datasets/contours-administratifs/"

#Unités urbaines (lien communes-unités urbaines INSEE)
COM_URL = 'https://contours-administratifs.s3.rbx.io.cloud.ovh.net/2026/geojson/communes-5m.geojson'

#Départements
DEP_URL = 'https://contours-administratifs.s3.rbx.io.cloud.ovh.net/2026/geojson/departements-50m.geojson'

#table référentiel géographique (liens unités-urbaine-communes et académie-départements)
REF_GEO = 'http://data.enseignementsup-recherche.gouv.fr/explore/dataset/fr-esr-referentiel-geographique/download/?format=json&timezone=Europe/Berlin'

#Régions
REG_URL ='https://contours-administratifs.s3.rbx.io.cloud.ovh.net/2026/geojson/regions-50m.geojson'
REG_OUTRE_MER = ['R986', 'R988', 'R987', 'R989', 'R975', 'R977', 'R978', 'R984']  # regroupées dans R00

#Pays
WORLD_URL = "https://naturalearth.s3.amazonaws.com/10m_cultural/ne_10m_admin_0_countries.zip"
WORLD_COLS = ['ADM0_A3', 'ISO_A3', 'ISO_A3_EH', 'BRK_A3', 'GU_A3', 'SU_A3', 'SOV_A3']
LIST_MISSING = ['GIB', 'NRU', 'CYM', 'CPV', 'BRB', 'GRD', 'SGP', 'SXM', 'FSM', 'DMA', 'IMN', 'MUS', 'TUV', 'HKG', 'KIR', 'MLT', 'GUM', 'MAC', 'FRO', 'KNA', 'ASM', 'TCA', 'BMU', 'GIB', 'SMR', 'MAF', 'VCT', 'MNP', 'CUW', 'BHR', 'ATG', 'VGB', 'VAT', 'COM', 'AND', 'MCO', 'SYC', 'MDV', 'MHL', 'LIE', 'TON', 'STP', 'WSM', 'PLW', 'ABW', 'LCA']

#MongoDB
MONGO_DB = "paysage-staging"
MONGO_COLLECTION = "geographicalcategories2"
MONGO_COLLECTION_SOURCE = "geographicalcategories_hafsa"