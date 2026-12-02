import os
import re
import json
import subprocess
import pandas as pd
from bson import json_util
 
from dotenv import load_dotenv
from pymongo import MongoClient

 
from config import (
    MONGO_DB, MONGO_COLLECTION,
    MONGO_COLLECTION_SOURCE,
)
 
 
#remplacer toutes les geometries
def replace(row, dict_all):
    if dict_all.get(row['originalId']) is not None:
        return dict_all[row['originalId']]
    else:
        return row['geometry']
 
 
def update_carte(df_all, dict_all):
    df_all.loc[:, 'geometry'] = df_all.apply(lambda row: replace(row, dict_all), axis=1)
    return df_all
 
 
def save_dict(d, fichier):
    with open(fichier, "w", encoding="utf-8") as f:
        json.dump(d, f)
 
 
#dump MongoDB
def dump_mongo(fichier):
    load_dotenv()
 
    u = os.getenv("MONGO_URL")
    MONGOIMPORT = os.getenv("MONGOIMPORT")
    if not u:
        raise SystemExit("MONGO_URL n'est pas dans le .env")
    if not MONGOIMPORT:
            raise SystemExit("MONGOIMPORT n'est pas dans le .env - c'est le chemin vers mongoDB en local")
 
    base, db, query = re.match(r"^(mongodb(?:\+srv)?://[^/?]+)/?([^?]*)\??(.*)$", u.strip()).groups()
    if db and "authSource" not in query:
        query = "&".join(x for x in [query, f"authSource={db}"] if x)
 
    r = subprocess.run(
        [
            MONGOIMPORT,
            f"--uri={base}/?{query}",
            f"--db={MONGO_DB}",
            f"--collection={MONGO_COLLECTION}",
            f"--file={fichier}",
            "--jsonArray",
        ],
        capture_output=True, text=True,
    )
    print(r.returncode)
    print(r.stdout)
    print(r.stderr.replace(u, "***"))

#import de la carte depuis MongoDB
def get_carte_mongo(db=MONGO_DB, collection=MONGO_COLLECTION_SOURCE, fichier=None):
    load_dotenv()

    u = os.getenv("MONGO_URL")
    if not u:
        raise SystemExit("MONGO_URL n'est pas définie dans l'environnement.")

    client = MongoClient(u)
    try:
        docs = list(client[db][collection].find({}))
    finally:
        client.close()
        
    docs = json.loads(json_util.dumps(docs))
    df = pd.DataFrame(docs)

    if fichier:   # copie locale 
        df.to_json(fichier, orient="records")

    print(len(df), "documents importés depuis", f"{db}.{collection}")
    return df

#exporter geojson

def save_geojson(dict_x, name):
    import json

    features = [
        {
            "type": "Feature",
            "properties": {"code": code},
            "geometry": geom,
        }
        for code, geom in dict_x.items()
    ]

    geojson = {
        "type": "FeatureCollection",
        "features": features,
    }

    with open(f"{name}.geojson", "w", encoding="utf-8") as f:
        json.dump(geojson, f, ensure_ascii=False)