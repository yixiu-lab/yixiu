"""Download traceable Sentinel-2 crops for a documented photovoltaic lake case."""
import json
import hashlib
import math
import sys
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
DEST=ROOT/'server/backend/data/cases/tiangang'
DEST.mkdir(parents=True,exist_ok=True)
BBOX=[117.90,33.18,118.03,33.30]
API='https://earth-search.aws.element84.com/v1/search'
SESSION=requests.Session()
SESSION.mount('https://',HTTPAdapter(max_retries=Retry(total=4,backoff_factor=.8,status_forcelist=[429,500,502,503,504])))

def search(year):
    query=dict(collections='sentinel-2-l2a',bbox=','.join(map(str,BBOX)),datetime=f'{year}-10-15T00:00:00Z/{year}-12-10T23:59:59Z',limit=50)
    r=SESSION.get(API,params=query,timeout=(10,30));r.raise_for_status()
    features=r.json()['features']
    features.sort(key=lambda f:f['properties'].get('eo:cloud_cover',100))
    (DEST/f'catalog-{year}.json').write_text(json.dumps(r.json(),ensure_ascii=False),encoding='utf-8')
    return features

def download():
    import numpy as np
    import rasterio
    import certifi
    from rasterio.warp import transform_bounds
    from rasterio.windows import from_bounds
    from rasterio.enums import Resampling
    crs='EPSG:32650'
    west,south,east,north=transform_bounds('EPSG:4326',crs,*BBOX,densify_pts=21)
    west=math.floor(west/20)*20;south=math.floor(south/20)*20
    east=math.ceil(east/20)*20;north=math.ceil(north/20)*20
    width=round((east-west)/20);height=round((north-south)/20)
    transform=rasterio.transform.from_origin(west,north,20,20)
    manifest=dict(ready=True,provider='Copernicus Sentinel-2 / Element 84 Earth Search',license='Copernicus Sentinel data, free and open',catalog_url=API,bbox_requested=BBOX,crs=crs,pixel_size_m=20,grid_shape=[height,width],bounds_utm=[west,south,east,north],bbox=list(transform_bounds(crs,'EPSG:4326',west,south,east,north)),scenes=[])
    previous=json.loads((DEST/'manifest.json').read_text(encoding='utf-8')) if (DEST/'manifest.json').exists() else {}
    env=dict(GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR',CPL_VSIL_CURL_ALLOWED_EXTENSIONS='.tif',GDAL_HTTP_TIMEOUT=30,GDAL_HTTP_MAX_RETRY=3,GDAL_HTTP_RETRY_DELAY=1,CURL_CA_BUNDLE=certifi.where())
    with rasterio.Env(**env):
        for year in (2022,2025):
            item=json.loads((DEST/f'selected-{year}.json').read_text(encoding='utf-8'))
            stack=[];calibration={};links={}
            for band in ['blue','green','red','nir','swir16','scl']:
                asset=item['assets'][band];url=asset['href'];links[band]=url
                local=DEST/f'{year}-{band}.tif'
                arr=None
                prior=next((s for s in previous.get('scenes',[]) if s['year']==year),{})
                if local.exists():
                    try:
                        with rasterio.open(local) as ds:
                            tags=ds.tags()
                            source_matches=(tags.get('item_id')==item['id'] and tags.get('source_href')==url) or (not tags.get('item_id') and prior.get('id')==item['id'] and prior.get('assets',{}).get(band)==url)
                            if source_matches and ds.transform==transform and ds.width==width and ds.height==height and str(ds.crs)==crs:arr=ds.read(1)
                    except rasterio.errors.RasterioIOError:pass
                if arr is None:
                    print('DOWNLOAD',year,band,flush=True)
                    with rasterio.open(url) as ds:
                        if str(ds.crs)!=crs:raise RuntimeError('Source CRS changed; grid warp required')
                        window=from_bounds(west,south,east,north,ds.transform)
                        arr=ds.read(1,window=window,out_shape=(height,width),out_dtype='uint8' if band=='scl' else 'float32',resampling=Resampling.nearest if band=='scl' else Resampling.average)
                    with rasterio.open(local,'w',driver='GTiff',height=height,width=width,count=1,dtype=arr.dtype,crs=crs,transform=transform,nodata=0,compress='deflate') as dst:
                        dst.write(arr,1);dst.update_tags(item_id=item['id'],source_href=url)
                if band=='scl':continue
                stack.append(arr)
                meta=asset['raster:bands'][0]
                applied=item['properties'].get('earthsearch:boa_offset_applied')
                if meta.get('offset',0)!=0 and applied is not True:raise RuntimeError('偏移标记不明确，不能猜测校准值；请核对来源或选择已验证数据')
                # E84 legacy COGs can retain an incorrect raster:bands.offset.
                # Never subtract a radiometric offset twice. Ambiguous flags
                # are rejected above; no independent accuracy claim is implied.
                calibration[band]=dict(scale=meta['scale'],offset=0 if applied is True else meta.get('offset',0),declared_offset=meta.get('offset',0),boa_offset_already_applied=applied)
            file=DEST/f'{year}-bands.tif'
            with rasterio.open(file,'w',driver='GTiff',height=height,width=width,count=5,dtype='float32',crs=crs,transform=transform,nodata=0,compress='deflate') as dst:
                dst.write(np.stack(stack));dst.descriptions=('blue','green','red','nir','swir16');dst.update_tags(source=item['id'],resampling='10m continuous bands averaged to 20m; SCL nearest',unit='source DN, calibration in manifest')
            def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
            scl=DEST/f'{year}-scl.tif'
            manifest['scenes'].append(dict(year=year,id=item['id'],datetime=item['properties']['datetime'],cloud_cover_scene=item['properties']['eo:cloud_cover'],file=file.name,scl_file=scl.name,sha256=sha(file),scl_sha256=sha(scl),calibration=calibration,assets=links,stac_file=f'selected-{year}.json'))
    (DEST/'manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8')
    print('READY',manifest['grid_shape'],flush=True)

if __name__=='__main__':
    if '--download' in sys.argv:
        download();sys.exit(0)
    for year in (2022,2025):
        scenes=search(year)
        print(year,[(f['id'],f['properties'].get('eo:cloud_cover'),f['bbox']) for f in scenes[:6]])
        if scenes:
            item=scenes[0]
            (DEST/f'selected-{year}.json').write_text(json.dumps(item,ensure_ascii=False,indent=2),encoding='utf-8')
            print('ASSET',item['assets'].get('green'))
