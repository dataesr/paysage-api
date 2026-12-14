import os
import io
import gzip
import re
import json
import requests
import subprocess
import pandas as pd
import geopandas as gpd
from bson import json_util
 
from dotenv import load_dotenv
from pymongo import MongoClient

 
from config import (
    MONGO_DB, MONGO_COLLECTION,
    MONGO_COLLECTION_SOURCE,
    API_DATA_GOUV,PATTERNS,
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

#Importing the map from MongoDB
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

    if fichier:   # local copy
        df.to_json(fichier, orient="records")

    print(len(df), "documents importés depuis", f"{db}.{collection}")
    return df

#export geojson

def save_geojson(dict_x, name):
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

#dezip a file

def read_geo(url):
    r = requests.get(url, timeout=300)
    r.raise_for_status()
    c = r.content
    if c[:2] == b"\x1f\x8b":
        c = gzip.decompress(c)
    return gpd.read_file(io.BytesIO(c), driver="GeoJSON")

#update urls in config.py

def update_config():
    resources = requests.get(API_DATA_GOUV, timeout=30).json()["resources"]
    trouve = {k: {int(m[1]): r for r in resources if (m := re.match(p, r["title"]))}
              for k, p in PATTERNS.items()}
    annee = max(set.intersection(*map(set, trouve.values())))
    print("Dernière année :", annee)

    with open("config.py", encoding="utf-8") as f:
        txt = f.read()
    new = txt
    for k in PATTERNS:
        u = trouve[k][annee]["latest"] 
        new, n = re.subn(rf"^({k}\s*=\s*)(['\"]).*?\2",
                         lambda m: f"{m[1]}{m[2]}{u}{m[2]}", new, flags=re.M)
        if n == 0:
            print(f"{k} introuvable dans config.py")

    if new == txt:
        return print("config.py est déjà à jour")
    for a, b in zip(txt.splitlines(), new.splitlines()):
        if a != b: print("-", a, "\n+", b)
    with open("config.py", "w", encoding="utf-8") as f:
        f.write(new)
    print("config.py mis à jour")