import io
import re
import json
import zipfile
from collections import Counter
import requests
import pandas as pd
import geopandas as gpd
import shapely

from fonctions_export import read_geo

from config import (
    COM_URL, DEP_URL, REF_GEO, REG_URL, REG_OUTRE_MER,
    WORLD_URL, WORLD_COLS, LIST_MISSING,
)

#Conversion to valid geometry shape
def to_geom(v):
    if v is None or (isinstance(v, float) and pd.isna(v)):
        return None
    if isinstance(v, shapely.geometry.base.BaseGeometry):
        return v
    if isinstance(v, str):
        return shapely.from_wkt(v)
    if isinstance(v, (bytes, bytearray)):
        return shapely.from_wkb(v)
    if isinstance(v, dict):                      
        return shapely.from_geojson(json.dumps(v))
    if hasattr(v, "geometry"):                   
        return shapely.union_all(list(v.geometry))
    return None

#Repairing invalid geometries
def to_valid(g):
    if g is None:
        return None
    return g if shapely.is_valid(g) else shapely.make_valid(g)


#keep only the polygons
def only_polygons(g):
    if g is None or g.geom_type in ("Polygon", "MultiPolygon"):
        return g
    polys = [p for p in getattr(g, "geoms", []) if p.geom_type in ("Polygon", "MultiPolygon")]
    return shapely.union_all(polys) if polys else None


#Union of several polygons into one
def join_geojson(x, aca_dep, dict_dep_geom):
    geoms = [dict_dep_geom[d] for d in aca_dep.get(x, [])
             if dict_dep_geom.get(d) is not None]
    if not geoms:
        return None
    try:
        return shapely.union_all(geoms)
    except shapely.errors.GEOSException:
        return shapely.union_all(geoms, grid_size=1e-6)


#Verification: map identifiers without geometry for a given level
def ids_manquants(df, level, dict_geom):
    return [x for x in list(df[df.level == level].originalId) if x not in list(dict_geom.keys())]

#Cities - we create a dictionary where the key is the city code and the value is the associated polygon
def get_com():
    com = read_geo(COM_URL)
    com['originalId'] = com.loc[:,'code']
    com['geometry_com'] = com.loc[:, 'geometry'].apply(lambda g: json.loads(shapely.to_geojson(g)))
    dict_com = dict(zip(com['originalId'], com['geometry_com']))
    return dict_com

#Urban Unity - we create a dictionary where the key is the urban unity code and the value is the associated polygon
def get_uu(df,dict_com):
    #create a dictionary where the key is an urban unity and the value is a list of the cities that compose it
    com_uu = pd.read_json(REF_GEO)
    com_uu['com_id'] = com_uu.fields.apply(lambda x: x['com_code'])
    com_uu['uu_id'] = com_uu.fields.apply(lambda x: str(x['uucr_id']).replace('UU','') if 'UU' in str(x['uucr_id']) else None )
    com_uu = com_uu[['uu_id', 'com_id']].drop_duplicates()
    com_uu = pd.DataFrame(com_uu.groupby('uu_id')['com_id'].apply(list)).reset_index()
    com_uu = dict(zip(com_uu['uu_id'], com_uu['com_id']))

    uu = df[df.level == 'urbanUnity'][['originalId', 'geometry']] 

    # dictionary of cities with valid geometry
    dict_com_geom = {k: only_polygons(to_valid(to_geom(v))) for k, v in dict_com.items()}

    # joining of cities into urban unity
    uu['geometry'] = uu['originalId'].apply(lambda x: join_geojson(x, com_uu, dict_com_geom))

    # coordinates in the same format as the previous one 
    uu['geometry_uu'] = uu['geometry'].apply(
        lambda g: json.loads(shapely.to_geojson(g)) if g is not None else None
    )

    print(Counter(type(v).__name__ for v in dict_com_geom.values()))
    print("Clés manquantes :", {d for com in com_uu.values() for d in com if d not in dict_com_geom})
    print("Unités urbaines sans géométrie :", uu.loc[uu['geometry'].isna(), 'originalId'].tolist())

    dict_aca = dict(zip(uu['originalId'], uu['geometry_uu']))
    return dict_aca


#Department - we create a dictionary where the key is the department code and the value is the associated polygon
def get_dep():
    dep = read_geo(DEP_URL)
    dep['originalId'] = dep.code.apply(lambda x: str('D' + x.zfill(3)))
    dep.loc[:, 'geometry_dep'] = dep.loc[:, 'geometry'].apply(lambda g: json.loads(shapely.to_geojson(g)))
    dict_dep = dict(zip(dep['originalId'], dep['geometry_dep']))
    return dict_dep


#Academy - we create a dictionary where the key is the academy code and the value is the associated polygon
def get_aca(df, dict_dep):
    #create a dictionary where the key is an urban unity and the value is a list of the cities that compose it
    aca_dep = pd.read_json(REF_GEO)
    aca_dep['dep_id'] = aca_dep.fields.apply(lambda x: x['dep_id'])
    aca_dep['aca_id'] = aca_dep.fields.apply(lambda x: x['aca_id'])
    aca_dep = aca_dep[['aca_id', 'dep_id']].drop_duplicates()
    aca_dep = pd.DataFrame(aca_dep.groupby('aca_id')['dep_id'].apply(list)).reset_index()
    aca_dep = dict(zip(aca_dep['aca_id'], aca_dep['dep_id']))

    aca = df[df.level == 'academy'][['originalId', 'geometry']]

   # dictionary of departments with valid geometry
    dict_dep_geom = {k: only_polygons(to_valid(to_geom(v))) for k, v in dict_dep.items()}

    # joining of departments into academy
    aca['geometry'] = aca['originalId'].apply(lambda x: join_geojson(x, aca_dep, dict_dep_geom))

    # coordinates in the same format as the previous one  
    aca['geometry_aca'] = aca['geometry'].apply(
        lambda g: json.loads(shapely.to_geojson(g)) if g is not None else None
    )

    print(Counter(type(v).__name__ for v in dict_dep_geom.values()))
    print("Clés manquantes :", {d for deps in aca_dep.values() for d in deps if d not in dict_dep_geom})
    print("Académies sans géométrie :", aca.loc[aca['geometry'].isna(), 'originalId'].tolist())

    dict_aca = dict(zip(aca['originalId'], aca['geometry_aca']))
    return dict_aca


#Region - we create a dictionary where the key is the region code and the value is the associated polygon
def get_reg():
    reg = read_geo(REG_URL)
    reg['code'] = reg.code.apply(lambda x: str('R' + x))
    gdf = reg[reg.code.apply(lambda x: x in REG_OUTRE_MER)].copy()
    gdf['geometry_reg'] = gdf.geometry.make_valid()

    #R00 is a composite region consisting of the overseas collectivities.
    reg = pd.concat([reg, gpd.GeoDataFrame({'code': ['R00']}, geometry=[gdf.geometry_reg.union_all()])], ignore_index=True)
    reg.loc[:, 'geometry_reg'] = reg.loc[:, 'geometry'].apply(lambda g: json.loads(shapely.to_geojson(g)))

    dict_reg = dict(zip(reg['code'], reg['geometry_reg']))
    return dict_reg


#Country - we create a dictionary where the key is the country code and the value is the associated polygon
def get_pays(df):
    world = gpd.read_file(WORLD_URL)

    world = pd.DataFrame(world)
    world.loc[:, 'geometry_country'] = world.loc[:, 'geometry'].apply(lambda g: json.loads(shapely.to_geojson(g)))
    df = df[df.level == 'country']
    geometry_missing = world[world['ADM0_A3'].apply(lambda x: x in LIST_MISSING)]

    world2 = pd.concat([world[WORLD_COLS + ['geometry_country']], geometry_missing])

    cols = [c for c in WORLD_COLS if c in world2.columns]

    valid = re.compile(r'[A-Z]{3}')

    dict_world = {}
    for c in cols:
        for code, geom in zip(world2[c], world2.geometry_country):
            if isinstance(code, str) and valid.fullmatch(code):
                dict_world.setdefault(code, geom)

    missing = set(df['originalId']) - set(dict_world)
    print("Pays sans géométrie :", missing)

    return dict_world