"""Publication-style raster evidence maps; all labels reflect actual data scope."""
import csv
import html
import json
import threading
from pathlib import Path
import numpy as np
import rasterio
import matplotlib
matplotlib.use('Agg')
from matplotlib import pyplot as plt
from matplotlib.colors import ListedColormap,BoundaryNorm
from matplotlib.patches import Patch
from matplotlib.ticker import FuncFormatter,MaxNLocator
from PIL import Image

PLOT_LOCK=threading.RLock()
COLORS=['#d4dce2','#edf0eb','#3b718c','#27a6b5','#d48955']
LABELS=['无共同有效观测','稳定非水体','稳定水体','水体增加','水体减少']

def load(p):return json.loads(p.read_text(encoding='utf-8'))
def rgb(sr):return np.moveaxis(np.clip(sr[[2,1,0]]/.32,0,1)**(1/1.8),0,-1)
def build(folder,source):
    with PLOT_LOCK:
        return _build(folder,source)

def _build(folder,source):
    font=Path('C:/Windows/Fonts/msyh.ttc')
    if font.exists():
        from matplotlib.font_manager import FontProperties,fontManager
        fontManager.addfont(str(font));plt.rcParams['font.family']=FontProperties(fname=str(font)).get_name()
    plt.rcParams.update({'font.size':9,'axes.spines.top':False,'axes.spines.right':False,'axes.labelcolor':'#3e5060','text.color':'#24384a','svg.fonttype':'none','pdf.fonttype':42,'figure.facecolor':'white'})
    r=load(folder/'result.json');q=load(folder/'quality.json');m=load(source/'manifest.json')
    sr=np.load(folder/'reflectance.npz');idx=np.load(folder/'indices.npz')
    for year in ('2022','2025'):
        Image.fromarray((rgb(sr['sr_'+year])*255).astype('uint8')).save(folder/f'rgb-{year}.png')
    with rasterio.open(folder/'change.tif') as ds:codes=ds.read(1);bounds=ds.bounds
    extent=[bounds.left,bounds.right,bounds.bottom,bounds.top]
    def decorate(ax):
        ax.set_xlabel('UTM 东坐标 / km');ax.set_ylabel('UTM 北坐标 / km')
        ax.xaxis.set_major_formatter(FuncFormatter(lambda x,_:f'{x/1000:.0f}'))
        ax.yaxis.set_major_formatter(FuncFormatter(lambda y,_:f'{y/1000:.0f}'))
        ax.xaxis.set_major_locator(MaxNLocator(4));ax.yaxis.set_major_locator(MaxNLocator(4));ax.grid(alpha=.15,linewidth=.4)
        ax.annotate('N*',xy=(.94,.97),xytext=(.94,.86),xycoords='axes fraction',ha='center',arrowprops=dict(arrowstyle='-|>',color='#24384a'),fontsize=9)
        x=bounds.left+(bounds.right-bounds.left)*.06;y=bounds.bottom+(bounds.top-bounds.bottom)*.06
        ax.plot([x,x+2000],[y,y],color='white',linewidth=5);ax.plot([x,x+2000],[y,y],color='#233a4c',linewidth=2)
        ax.text(x,y+(bounds.top-bounds.bottom)*.025,'0          2 km',fontsize=8,color='#233a4c',bbox=dict(facecolor='white',alpha=.8,edgecolor='none',pad=1))
    fig,axes=plt.subplots(1,3,figsize=(16,7.7))
    titles=['2022-11-07 · 真彩色','2025-11-21 · 真彩色','共同有效范围 · 水体变化']
    for i,year in enumerate(('2022','2025')):
        axes[i].imshow(rgb(sr['sr_'+year]),extent=extent,interpolation='nearest')
        bad=np.zeros((*codes.shape,4));bad[codes==0]=[.8,.84,.87,.8];axes[i].imshow(bad,extent=extent,interpolation='nearest')
    cmap=ListedColormap(COLORS);norm=BoundaryNorm(np.arange(-.5,5),5)
    axes[2].imshow(codes,extent=extent,cmap=cmap,norm=norm,interpolation='nearest')
    for ax,title in zip(axes,titles):ax.set_title(title,pad=12);decorate(ax)
    fig.suptitle('天岗湖光伏区域水体变化核查专题图',fontsize=20,x=.065,ha='left',y=.96)
    fig.text(.065,.895,'研究矩形窗口 · 非项目批准红线 / 非违法面积认定',color='#687e91',fontsize=10)
    fig.legend(handles=[Patch(color=c,label=l) for c,l in zip(COLORS,LABELS)],loc='lower center',bbox_to_anchor=(.5,.13),ncol=5,frameon=False)
    fig.text(.065,.095,f'影像：Copernicus Sentinel-2 L2A / Earth Search；共同有效覆盖 {r["common_valid_percent"]}% · 核算分辨率 20m · MNDWI阈值 {r["params"]["threshold"]}',fontsize=9)
    fig.text(.065,.065,'坐标：WGS84 / UTM 50N（EPSG:32650）；*为投影格网北。面积使用 WGS84 Albers 逐像元等面积核算。',fontsize=9)
    fig.text(.065,.035,'水体变化受水位、季节和养殖管理影响；不能单独证明光伏拆除、违法占地或行洪能力。',fontsize=9,color='#9a623f')
    fig.subplots_adjust(top=.82,bottom=.24,left=.065,right=.98,wspace=.3)
    fig.savefig(folder/'thematic.png',dpi=180);fig.savefig(folder/'thematic.pdf');plt.close(fig)
    fig,axes=plt.subplots(1,2,figsize=(11,4.7))
    stats=r['statistics'][1:]
    axes[0].barh([s['name'] for s in stats],[s['area_m2']/10000 for s in stats],color=COLORS[1:]);axes[0].set_xlabel('共同有效范围内面积 / ha');axes[0].set_title('互斥变化分区面积')
    ss=r['sensitivity'];axes[1].plot([x['threshold'] for x in ss],[x['after_m2']/10000 for x in ss],'o-',color='#327a99',label='后期水体')
    axes[1].plot([x['threshold'] for x in ss],[x['before_m2']/10000 for x in ss],'o-',color='#879695',label='前期水体');axes[1].set_xlabel('MNDWI 阈值');axes[1].set_ylabel('水体面积 / ha');axes[1].set_title('阈值敏感性（非置信区间）');axes[1].legend(frameon=False)
    fig.text(.06,.025,'像元分类统计，无独立地面样本，不能由曲线推断分类准确率。',fontsize=9,color='#687e91');fig.tight_layout(rect=[0,.08,1,1]);fig.savefig(folder/'statistics.svg');fig.savefig(folder/'statistics.png',dpi=160);plt.close(fig)
    with (folder/'statistics.csv').open('w',encoding='utf-8-sig',newline='') as f:
        writer=csv.writer(f);writer.writerow(['类别','共同有效/无效像元数','等面积核算面积(㎡)','面积(ha)'])
        for s in r['statistics']:writer.writerow([s['name'],s['pixels'],s['area_m2'],round(s['area_m2']/10000,6)])
    def esc(x):return html.escape(str(x))
    body='<!doctype html><html lang="zh-CN"><meta charset="utf-8"><title>天岗湖水体变化核查报告</title><style>body{font:15px/1.85 "Microsoft YaHei",sans-serif;max-width:1150px;margin:40px auto;color:#24384a;padding:25px}h1{font-size:28px}h2{font-size:19px;border-bottom:1px solid #dbe3e9;padding-bottom:10px}img{width:100%}table{border-collapse:collapse;width:100%}th,td{padding:10px;border:1px solid #dce4eb;text-align:left}small{color:#6e8090}.conclusion{padding:18px;background:#eef5f8;border-left:4px solid #3b718c}@media print{body{margin:0;padding:0}img,table{break-inside:avoid}}</style>'
    body+='<small>光域 · 真实来源案例 / 遥感证据内部核查</small><h1>天岗湖光伏区域水体变化核查</h1><h2>一、真实问题与本次核查边界</h2><p>公开报道记载该区域光伏设施与行洪空间冲突及有序整改。本次回答两期影像中水体光谱变化及优先核查位置；研究窗口不是批准红线，报道中的面积数字不作为本次测量结果。</p>'
    body+='<ul>'+''.join(f'<li><a href="{esc(s["url"])}">{esc(s["publisher"])} · {esc(s["title"])}</a></li>' for s in q['sources'])+'</ul>'
    body+='<h2>二、数据及方法</h2><table><tr><th>影像</th><th>日期</th><th>源文件 SHA256</th></tr>'+''.join(f'<tr><td>{esc(s["id"])}</td><td>{esc(s["datetime"])}</td><td style="word-break:break-all">{s["sha256"]}</td></tr>' for s in m['scenes'])+'</table>'
    body+=f'<p>20m 共同网格，SCL 有效类别4/5/6，云和无效边缘扩展 {r["params"]["cloud_margin"]} 像元。反射率按 manifest 校准；MNDWI &gt; {r["params"]["threshold"]} 且 NDVI &lt; 0.3 识别水体。仅比较共同有效范围（{r["common_valid_percent"]}%）。{esc(r["area_method"])}。</p>'
    body+='<h2>三、专题图与定量结果</h2><img src="thematic.png" alt="两期影像与变化分区专题图"><img src="statistics.svg" alt="分区面积与阈值敏感性">'
    body+=f'<p>前期水体 {r["before_water_m2"]/10000:,.4f} ha，后期水体 {r["after_water_m2"]/10000:,.4f} ha；面积分区残差 {r["budget_residual_m2"]} ㎡。四位小数用于复算，不代表地面测量精度。</p>'
    body+='<h2>四、处置建议与内部结论</h2><p class="conclusion">'+esc(r['decision'])+'</p><ol><li>以变化图斑确定现场核验优先顺序，核实水位和养殖排水背景。</li><li>调取河湖管理范围、行洪通道和项目批准红线，开展法定界线叠加。</li><li>补充现场照片、定位记录和主管部门材料，再判断整改或补正。</li></ol><ul>'+''.join('<li>'+esc(x)+'</li>' for x in r['limits'])+'</ul><p>完整源影像裁剪、STAC、参数、执行轨迹、指数栅格、变化图层及 SHA256 清单随证据包交付。后续复核意见单独保存，不改写本次计算证据。</p></html>'
    (folder/'report.html').write_text(body,encoding='utf-8')
