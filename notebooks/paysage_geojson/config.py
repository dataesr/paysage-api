#Files
FICHIER_CARTE = './carte.json'
FICHIER_CARTE_UPDATE = 'carte_update.json'

#api data.gouv where can the administrative boundaries be found
API_DATA_GOUV = "https://www.data.gouv.fr/api/1/datasets/contours-administratifs/"

#Urban units (link between cities and urban units)
COM_URL = 'https://www.data.gouv.fr/api/1/datasets/r/78a4cc52-8f34-4cf4-9a98-e9a207a7d9cf'

#Departments
DEP_URL = 'https://www.data.gouv.fr/api/1/datasets/r/83eb4214-a05c-4d31-bd3a-39f2ea980bc2'

#geographic reference table (links between urban units and cities, and between academies and departments)
REF_GEO = 'http://data.enseignementsup-recherche.gouv.fr/explore/dataset/fr-esr-referentiel-geographique/download/?format=json&timezone=Europe/Berlin'

#Regions
REG_URL ='https://www.data.gouv.fr/api/1/datasets/r/bd8c2d68-3454-4161-9ee6-50e018c1d69a'
REG_OUTRE_MER = ['R986', 'R988', 'R987', 'R989', 'R975', 'R977', 'R978', 'R984']  # gathered in R00

#Countries
WORLD_URL = "https://naturalearth.s3.amazonaws.com/10m_cultural/ne_10m_admin_0_countries.zip"
WORLD_COLS = ['ADM0_A3', 'ISO_A3', 'ISO_A3_EH', 'BRK_A3', 'GU_A3', 'SU_A3', 'SOV_A3']
LIST_MISSING = ['GIB', 'NRU', 'CYM', 'CPV', 'BRB', 'GRD', 'SGP', 'SXM', 'FSM', 'DMA', 'IMN', 'MUS', 'TUV', 'HKG', 'KIR', 'MLT', 'GUM', 'MAC', 'FRO', 'KNA', 'ASM', 'TCA', 'BMU', 'GIB', 'SMR', 'MAF', 'VCT', 'MNP', 'CUW', 'BHR', 'ATG', 'VGB', 'VAT', 'COM', 'AND', 'MCO', 'SYC', 'MDV', 'MHL', 'LIE', 'TON', 'STP', 'WSM', 'PLW', 'ABW', 'LCA']

#MongoDB
MONGO_DB = "paysage-staging"
MONGO_COLLECTION = "geographicalcategories2"
MONGO_COLLECTION_SOURCE = "geographicalcategories_hafsa"

#REGEX
PATTERNS = {
    "COM_URL": r"^Communes (\d{4}) 5m \(format GeoJSON compressé GZ\)$",
    "DEP_URL": r"^D[ée]partements (\d{4}) 50m \(format GeoJSON compressé GZ\)$",
    "REG_URL": r"^R[ée]gions (\d{4}) 50m \(format GeoJSON compressé GZ\)$",
}