"""Bài 8. Đọc part-* từ thư mục kết quả."""
import sys
from pathlib import Path
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter

def load(folder, name, columns):
    files = sorted((Path(folder)/('out_'+name)).glob('part-*'))
    return pd.concat([pd.read_csv(f, sep='\t', names=columns.split(),
                      keep_default_na=False) for f in files if f.stat().st_size],
                      ignore_index=True)

def data(folder):
    m = load(folder,'month_delay','month arr dep total')
    c = load(folder,'top5_carrier','carrier n avg')
    o = load(folder,'top10_origin','airport n minutes')
    r = load(folder,'month_rate','month n late rate')
    t = m.merge(r,on='month',validate='one_to_one').sort_values('month')
    if list(t.month)!=list(range(1,13)) or len(c)!=5 or len(o)!=10:
        raise ValueError('Thiếu kết quả, kiểm tra part-*')
    return t,c,o

if __name__=='__main__':
    dest = Path(sys.argv[1])
    t,c,o = data(dest)
    blue,red='#15527A','#B2451D'
    plt.rcParams.update({'font.size':11,'axes.spines.top':False,
                         'axes.spines.left':False,'axes.spines.right':False})
    fig,ax = plt.subplots(figsize=(10,5),layout='constrained')
    bx = ax.twinx()
    l1=ax.plot(t.month,t.total/60,'o-',color=blue,lw=2.4,label='Tổng giờ trễ')
    l2=bx.plot(t.month,t.rate,'s--',color=red,lw=2,label='Tỷ lệ chuyến trễ')
    ax.set(xticks=range(1,13),xlabel='Tháng')
    ax.set_ylabel('Thời gian trễ (giờ)',color=blue)
    ax.yaxis.set_major_formatter(FuncFormatter(lambda v,_:f'{v:,.0f}'.replace(',','.')))
    bx.set_ylabel('Chuyến trễ (%)',color=red)
    ax.tick_params(axis='y',colors=blue)
    bx.tick_params(axis='y',colors=red)
    ax.grid(axis='y',alpha=.2)
    fig.suptitle('Thời gian và tỷ lệ trễ theo tháng, 1987–1996',weight='bold')
    ax.legend(handles=l1+l2,loc='lower center',bbox_to_anchor=(.5,1),ncol=2,frameon=False)
    fig.savefig(dest/'thang.png',dpi=200)
    plt.close(fig)
    fig,ax = plt.subplots(figsize=(10,5.4),layout='constrained')
    bars=ax.barh(o.airport,o.minutes/60,color=[red]+[blue]*9,height=.65)
    ax.invert_yaxis()
    ax.set(xlabel='Tổng thời gian trễ khởi hành (giờ)',ylabel='Sân bay đi (mã IATA)')
    ax.bar_label(bars,labels=[f'{v/60:,.0f}'.replace(',','.') for v in o.minutes],padding=6)
    ax.set_xlim(0,o.minutes.max()/60*1.18)
    ax.xaxis.set_major_formatter(FuncFormatter(lambda v,_:f'{v:,.0f}'.replace(',','.')))
    ax.set_title('10 sân bay có tổng thời gian trễ khởi hành cao nhất',weight='bold')
    fig.savefig(dest/'san_bay.png',dpi=200)
