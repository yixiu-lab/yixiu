"""Local, reproducible Sentinel-2 water-change evidence for PV internal review.

Never interprets spectral water change as illegal PV area or removal evidence.
Both the agent and manual controls call the same registered tools in order.
"""
from __future__ import annotations
import hashlib
import json
import math
import shutil
import time
from pathlib import Path
import numpy as np
import rasterio
from rasterio.features import shapes
from rasterio.transform import array_bounds
from pyproj import Transformer
from scipy import ndimage
from shapely.geometry import shape, mapping
from shapely.ops import transform as transform_geom

VERSION='PV-RS-1.0'
DATA=Path(__file__).resolve().parents[1]/'data/cases/tiangang'
TOOLS=[
    dict(id='quality',name='影像质量准入',description='核对源文件、空间网格、SCL、有效像元和来源校验值'),
    dict(id='reflectance',name='地表反射率校准',description='按各波段 STAC 的 scale/offset 还原反射率'),
    dict(id='indices',name='水体与植被指数',description='计算 MNDWI、NDVI，限定两期共同有效范围'),
    dict(id='change',name='变化分区与敏感性',description='计算增减水体、互斥面积、阈值敏感性及待核查图斑'),
    dict(id='report',name='研判与规范成果',description='形成专题图、统计图、GeoTIFF、GeoJSON、CSV 和可复算证据'),
]
SOURCES=[dict(title='最高检、水利部通报光伏电站侵占河道案例，今年来多地部署治理',publisher='新京报',date='2024-08-19',url='https://m.bjnews.com.cn/detail/1724052533129830.html'),dict(title='宿迁市长赴天岗湖督办整改（来源：宿迁发布）',publisher='凤凰网江苏',date='2023-02-08',url='https://js.ifeng.com/c/8NDJ5ufW0bd'),dict(title='Sentinel-2 产品与反射率定义',publisher='Copernicus',url='https://sentiwiki.copernicus.eu/web/s2-products'),dict(title='Earth Search 数据目录说明',publisher='Element 84',url='https://element84.com/geospatial/introducing-earth-search-v1-new-datasets-now-available/')]

def load_json(path):return json.loads(Path(path).read_text(encoding='utf-8-sig'))
def save_json(path,data):
    path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
    temp=path.with_suffix(path.suffix+'.tmp')
    temp.write_text(json.dumps(data,ensure_ascii=False,allow_nan=False,indent=2),encoding='utf-8');temp.replace(path)
def digest(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def params(raw):
    if not isinstance(raw,dict):raise ValueError('分析参数必须为对象')
    result={}
    for key,default,lo,hi in [('threshold',0,-.2,.4),('min_patch_m2',3600,400,1e7),('cloud_margin',1,0,3)]:
        value=raw.get(key,default)
        if isinstance(value,bool):raise ValueError('参数不能为布尔值')
        try:value=float(value)
        except (TypeError,ValueError):raise ValueError('参数需为有限数字')
        if not math.isfinite(value) or not lo<=value<=hi:raise ValueError(f'{key} 需在 {lo}～{hi} 之间')
        if key=='cloud_margin' and int(value)!=value:raise ValueError('云边缘扩展需为整数像元')
        result[key]=int(value) if key=='cloud_margin' else value
    return result

def catalog():
    path=DATA/'manifest.json'
    m=load_json(path) if path.exists() else dict(ready=False,scenes=[])
    return dict(id='tiangang',name='天岗湖光伏区域 · 水体变化核查',question='公开报道的光伏与行洪空间冲突区域，当前影像呈现怎样的水体变化，应当优先核实哪里？',scope='两期遥感证据核查；不判定违法面积、拆除完成或行洪能力',sources=SOURCES,tools=TOOLS,**m)

def grid_areas(transform,height,width,crs):
    """Area of each cell in an ellipsoidal equal-area projection, not 400m² blindly."""
    x,y=np.meshgrid(np.arange(width+1)*transform.a+transform.c,np.arange(height+1)*transform.e+transform.f)
    t=Transformer.from_crs(crs,'+proj=aea +lat_1=25 +lat_2=47 +lat_0=0 +lon_0=105 +datum=WGS84 +units=m',always_xy=True)
    x,y=t.transform(x,y);x-=x[0,0];y-=y[0,0]
    xs=[x[:-1,:-1],x[:-1,1:],x[1:,1:],x[1:,:-1]]
    ys=[y[:-1,:-1],y[:-1,1:],y[1:,1:],y[1:,:-1]]
    return np.abs(sum(xs[i]*ys[(i+1)%4]-xs[(i+1)%4]*ys[i] for i in range(4)))*.5

def quality(folder,p):
    m=catalog()
    if not m.get('ready'):raise ValueError('案例源影像尚未完整下载，请先准备数据')
    arrays={};reference=None
    for scene in m['scenes']:
        year=str(scene['year']);file=DATA/scene['file'];sclfile=DATA/scene['scl_file']
        if digest(file)!=scene['sha256'] or digest(sclfile)!=scene['scl_sha256']:raise ValueError('源影像校验值变化，已阻止分析，请核对来源')
        with rasterio.open(file) as ds,rasterio.open(sclfile) as sc:
            key=(str(ds.crs),tuple(ds.transform),ds.height,ds.width)
            if reference and key!=reference:raise ValueError('两期影像网格不同，禁止逐像元比较')
            if key!=(str(sc.crs),tuple(sc.transform),sc.height,sc.width):raise ValueError('SCL 与反射率网格不同')
            if ds.count!=5:raise ValueError('需蓝、绿、红、近红外、短波红外五个波段')
            if ds.width*ds.height>4_000_000:raise ValueError('影像超过本地任务规模限制')
            dn=ds.read();scl=sc.read(1);reference=key
            cloud=~np.isin(scl,[4,5,6])
            if p['cloud_margin']:cloud=ndimage.binary_dilation(cloud,iterations=p['cloud_margin'])
            valid=(~cloud)&np.all(np.isfinite(dn)&(dn>0),axis=0)
            arrays['dn_'+year]=dn;arrays['valid_'+year]=valid
            scene['valid_pixels']=int(valid.sum());scene['quality_valid_percent']=round(valid.mean()*100,3)
            meta=dict(crs=str(ds.crs),transform=list(ds.transform)[:6],height=ds.height,width=ds.width,bounds=list(ds.bounds))
    valid=arrays['valid_2022']&arrays['valid_2025']
    if valid.mean()<.5:raise ValueError('两期共同有效覆盖不足 50%，需要重新选择影像')
    arrays['common_quality']=valid
    np.savez_compressed(folder/'quality.npz',**arrays)
    result=dict(grid=meta,scenes=m['scenes'],common_quality_pixels=int(valid.sum()),common_quality_percent=round(valid.mean()*100,3),masked_scl=[0,1,2,3,7,8,9,10,11],cloud_margin_pixels=p['cloud_margin'],sources=SOURCES)
    save_json(folder/'quality.json',result)
    return dict(summary=f'共同有效覆盖 {result["common_quality_percent"]}% · 20m 同网格',artifact='quality.json')

def reflectance(folder,p):
    quality_data=load_json(folder/'quality.json');q=np.load(folder/'quality.npz');data={}
    for scene in quality_data['scenes']:
        year=str(scene['year']);dn=q['dn_'+year]
        factors=scene['calibration']
        for i,band in enumerate(['blue','green','red','nir','swir16']):
            factor=factors[band]
            if not np.isfinite(factor['scale']) or not np.isfinite(factor['offset']):raise ValueError('缺少有效辐射尺度参数')
        sr=np.stack([dn[i]*factors[b]['scale']+factors[b]['offset'] for i,b in enumerate(['blue','green','red','nir','swir16'])])
        data['sr_'+year]=sr.astype('float32')
    data['common_quality']=q['common_quality']
    np.savez_compressed(folder/'reflectance.npz',**data)
    return dict(summary='两期按来源 scale / offset 分别还原，不混用原始 DN',artifact='reflectance.npz')

def indices(folder,p):
    d=np.load(folder/'reflectance.npz');out={};valid=d['common_quality'].copy()
    for year in ('2022','2025'):
        _,g,r,n,s=d['sr_'+year]
        good=(g+s>.02)&(n+r>.02)
        valid&=good
        out['mndwi_'+year]=np.divide(g-s,g+s,out=np.zeros_like(g),where=good)
        out['ndvi_'+year]=np.divide(n-r,n+r,out=np.zeros_like(g),where=good)
    out['valid']=valid
    if valid.mean()<.5:raise ValueError('分母与质量筛选后共同有效覆盖不足 50%')
    np.savez_compressed(folder/'indices.npz',**out)
    return dict(summary='MNDWI=(绿−短波红外)/(绿+短波红外)；NDVI 排除明显植被',artifact='indices.npz')

def change(folder,p):
    d=np.load(folder/'indices.npz');meta=load_json(folder/'quality.json')['grid']
    transform=rasterio.Affine(*meta['transform']);valid=d['valid']
    weights=grid_areas(transform,meta['height'],meta['width'],meta['crs'])
    def water(year,t):return valid&(d['mndwi_'+year]>t)&(d['ndvi_'+year]<.3)
    before,after=water('2022',p['threshold']),water('2025',p['threshold'])
    codes=np.zeros(valid.shape,dtype='uint8');codes[valid]=1
    codes[before&after]=2;codes[(~before)&after&valid]=3;codes[before&(~after)&valid]=4
    labels=['无有效观测','稳定非水体','稳定水体','水体增加','水体减少']
    stats=[dict(code=i,name=labels[i],pixels=int((codes==i).sum()),area_m2=round(float(weights[codes==i].sum()),2)) for i in range(5)]
    sensitivity=[]
    for threshold in sorted(set([round(p['threshold']-.1,3),p['threshold'],round(p['threshold']+.1,3)])):
        b,a=water('2022',threshold),water('2025',threshold)
        sensitivity.append(dict(threshold=threshold,before_m2=round(float(weights[b].sum()),2),after_m2=round(float(weights[a].sum()),2),gain_m2=round(float(weights[(~b)&a&valid].sum()),2),loss_m2=round(float(weights[b&(~a)&valid].sum()),2)))
    features=[];to_wgs=Transformer.from_crs(meta['crs'],4326,always_xy=True)
    to_area=Transformer.from_crs(meta['crs'],'+proj=aea +lat_1=25 +lat_2=47 +lat_0=0 +lon_0=105 +datum=WGS84 +units=m',always_xy=True)
    for geom,value in shapes(codes,mask=(codes>=3),transform=transform,connectivity=4):
        poly=shape(geom);area=transform_geom(to_area.transform,poly).area
        if area<p['min_patch_m2']:continue
        wgs=transform_geom(to_wgs.transform,poly)
        features.append(dict(type='Feature',geometry=mapping(wgs),properties=dict(change=int(value),name=labels[int(value)],area_m2=round(area,2),centroid=list(wgs.centroid.coords)[0])))
    features.sort(key=lambda f:f['properties']['area_m2'],reverse=True)
    for i,f in enumerate(features):f['properties']['patch_id']='RS-'+str(i+1).zfill(3)
    save_json(folder/'changes.geojson',dict(type='FeatureCollection',features=features))
    profile=dict(driver='GTiff',height=meta['height'],width=meta['width'],count=1,crs=meta['crs'],transform=transform,compress='deflate')
    with rasterio.open(folder/'change.tif','w',dtype='uint8',nodata=0,**profile) as dst:dst.write(codes,1);dst.update_tags(algorithm=VERSION,classes=json.dumps(labels,ensure_ascii=False))
    for year in ('2022','2025'):
        for index in ('mndwi','ndvi'):
            with rasterio.open(folder/f'{index}-{year}.tif','w',dtype='float32',nodata=-9999,**profile) as dst:dst.write(np.where(valid,d[index+'_'+year],-9999).astype('float32'),1)
    result=dict(algorithm=VERSION,params=p,statistics=stats,sensitivity=sensitivity,
        before_water_m2=round(float(weights[before].sum()),2),after_water_m2=round(float(weights[after].sum()),2),
        valid_area_m2=round(float(weights[valid].sum()),2),total_area_m2=round(float(weights.sum()),2),
        common_valid_percent=round(valid.mean()*100,3),patch_count=len(features),top_patches=[f['properties'] for f in features[:12]],
        pixel_size_m=20,area_method='逐像元四角转 WGS84 Albers 等面积投影后计算椭球等面积，未将每格直接视为400㎡',
        classification='MNDWI > 阈值且 NDVI < 0.3；仅两期共同有效像元；不等于光伏识别',
        limits=['20m 像元存在混合像元与边缘定位误差，未用地面样本检验分类准确率','两期同属秋季但相差14天，水位、降水和养殖排水可能影响光谱变化','水体变化不能单独证明光伏拆除、违法占地、河湖管理界线或行洪能力','研究矩形窗口不是项目批准红线；待补河湖管理范围与现场资料'],
        decision='遥感变化线索已形成；需结合界线和现场证据核验，不作拆除完成或合规通过结论')
    result['budget_residual_m2']=round(result['total_area_m2']-sum(x['area_m2'] for x in stats),2)
    if abs(result['budget_residual_m2'])>.1:raise ValueError('栅格分区面积收支不闭合')
    save_json(folder/'result.json',result)
    return dict(summary=f'输出 {len(features)} 个达到阈值的变化图斑；面积收支已闭合',artifact='result.json')

def report(folder,p):
    from services.pv_remote_maps import build
    build(folder,DATA)
    return dict(summary='专题图、统计图及可复核数据已生成，结论明确区分线索与事实',artifact='report.html')

HANDLERS=dict(quality=quality,reflectance=reflectance,indices=indices,change=change,report=report)
def tool(folder,p,name,completed,cache_root=None):
    ids=[t['id'] for t in TOOLS]
    if name not in ids:raise ValueError('工具不在允许调用列表中')
    index=ids.index(name)
    if completed!=ids[:index]:raise ValueError('请先完成前置工具，不能跳过质量与校准')
    started=time.perf_counter();reused=False
    stage_files={'quality':['quality.json','quality.npz'],'reflectance':['reflectance.npz'],'indices':['indices.npz']}
    if cache_root is not None and name in stage_files:
        # Parameters affecting these stages: source/calibration + cloud mask.
        # A threshold-only change reuses them, but source bytes are rechecked.
        if name=='quality':
            for scene in catalog()['scenes']:
                if digest(DATA/scene['file'])!=scene['sha256'] or digest(DATA/scene['scl_file'])!=scene['scl_sha256']:raise ValueError('源影像校验值改变，禁止复用缓存')
        key=hashlib.sha256(json.dumps([VERSION,digest(DATA/'manifest.json'),p['cloud_margin'],name]).encode()).hexdigest()[:24]
        cached=Path(cache_root)/key;check=cached/'sha256.json'
        try:
            hashes=load_json(check)
            if all(digest(cached/f)==hashes[f] for f in stage_files[name]):
                for f in stage_files[name]:shutil.copyfile(cached/f,folder/f)
                reused=True
        except (OSError,ValueError,KeyError):pass
        if not reused:
            result=HANDLERS[name](folder,p)
            cached.mkdir(parents=True,exist_ok=True)
            for f in stage_files[name]:shutil.copyfile(folder/f,cached/f)
            save_json(check,{f:digest(cached/f) for f in stage_files[name]})
        else:result=dict(summary='复用已校验中间结果；来源、校准与云参数一致',artifact=stage_files[name][0])
    else:result=HANDLERS[name](folder,p)
    file=folder/result['artifact']
    return dict(tool=name,name=TOOLS[index]['name'],status='completed',reused=reused,elapsed_ms=round((time.perf_counter()-started)*1000),sha256=digest(file),**result)
