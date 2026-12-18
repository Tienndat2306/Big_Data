import json
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter

def read(n):
    return {(m['task'],m['name']):m for m in json.loads(Path(n+'.json').read_text())['models']}

a=read('local')
b=read('docker') if Path('docker.json').exists() and len(read('docker'))==5 else read('cluster')
for chart in ['accuracy','timing']:
    acc=chart=='accuracy'
    keys=[k for k in b if not acc or k[0]=='multi']
    fig,ax=plt.subplots(figsize=(9,4.6),layout='constrained')
    for offset,source,color,label in [(-.19,a,'#21496B','Local'),(.19,b,'#BF582D','Cụm')]:
        vals=[source[k]['accuracy']*100 if acc else source[k]['fit']+source[k]['score'] for k in keys]
        bars=ax.barh([i+offset for i in range(len(keys))],vals,.34,color=color,label=label)
        ax.bar_label(bars,labels=[(f'{v:.3f}%' if acc else f'{v:.2f}').replace('.',',') for v in vals],padding=5,fontsize=11)
    ax.set_yticks(range(len(keys)),[n.replace('Random Forest','RF')+(' (2 lớp)' if t=='binary' else '') for t,n in keys])
    ax.invert_yaxis()
    ax.set_xlim(0,ax.get_xlim()[1]*1.18)
    ax.set_xlabel('Độ chính xác (%)' if acc else 'Huấn luyện và đánh giá (giây)')
    ax.spines[['right','top','left']].set_visible(False)
    ax.legend(loc='lower center',bbox_to_anchor=(.5,1),ncol=2,frameon=False)
    fig.savefig(chart+'.png',dpi=170)
    plt.close(fig)
