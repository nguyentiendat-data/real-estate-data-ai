"""A static analysis preview from output CSVs, not a screenshot of the web UI."""
import pandas as pd
from matplotlib import pyplot as plt
from src.config import ROOT,PROCESSED
def build():
    d=pd.read_csv(PROCESSED/"district_summary.csv")
    m=pd.read_csv(PROCESSED/"monthly_summary.csv")
    plt.rcParams.update({"font.family":"DejaVu Sans","font.size":10,"axes.spines.top":False,"axes.spines.right":False,"axes.edgecolor":"#d4e0d8","text.color":"#19382a","axes.labelcolor":"#50685a","xtick.color":"#50685a","ytick.color":"#50685a"})
    fig,axes=plt.subplots(1,2,figsize=(11.5,4.7),facecolor="#f3f7f1",gridspec_kw={"width_ratios":[1,1.25]})
    fig.suptitle("Housing Data Lab | Kết quả phân tích",x=.07,y=.985,ha="left",fontsize=17,fontweight="bold",color="#19382a")
    fig.text(.07,.865,"Dữ liệu mô phỏng · 1.194 tin hợp lệ · 6 dự án hư cấu",color="#50685a",fontsize=10)
    for ax in axes: ax.set_facecolor("#f3f7f1"); ax.grid(axis="x",alpha=.15);ax.set_axisbelow(True)
    ax=axes[0];d=d.sort_values("median_ppm_vnd");bars=ax.barh(d.district,d.median_ppm_vnd/1e6,color="#2a7655",height=.51);ax.bar_label(bars,fmt="%.1f",padding=4,color="#19382a");ax.set_xlim(0,85);ax.set_title("Giá/m² trung vị theo khu vực",loc="left",fontweight="bold",fontsize=12);ax.set_xlabel("Triệu đồng/m²");ax.spines["left"].set_visible(False);ax.tick_params(axis="y",length=0)
    ax=axes[1];bars=ax.bar([x[-2:] for x in m.month],m.listing_count,color="#82ad91",width=.7);ax.bar_label(bars,fontsize=8,padding=2);ax.set_ylim(0,max(m.listing_count)*1.2);ax.set_title("Số tin đăng theo tháng",loc="left",fontweight="bold",fontsize=12);ax.set_xlabel("Tháng năm 2026");ax.set_ylabel("Số tin");ax.grid(axis="y",alpha=.18);ax.grid(axis="x",visible=False)
    fig.text(.07,.02,"Nguồn: data/processed/district_summary.csv, monthly_summary.csv  |  Không phải giá giao dịch thật.",fontsize=9,color="#607067")
    fig.subplots_adjust(left=.12,right=.96,top=.76,bottom=.19,wspace=.36)
    fig.savefig(ROOT/"docs/analytics_preview.png",dpi=155,bbox_inches="tight",facecolor=fig.get_facecolor());plt.close(fig)
if __name__=="__main__":build()
