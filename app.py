from pathlib import Path
import streamlit as st
import pandas as pd
st.set_page_config(page_title='MEDIVIEW | 지역 보건기관 이용과 건강 수준',layout='wide')
from pathlib import Path
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
KEY=['시도','조사지역','연도']
RATE=['보건기관이용률','주관적건강인지율','고혈압진단경험률']
LABELS=dict(zip(RATE,['보건기관 이용률','주관적 건강인지율','고혈압 진단 경험률(30세 이상)']))
def filter_data(df, year, regions):
    return df.loc[(df['연도']==year)&df['시도'].isin(regions)].copy()
def kpi(df):
    return tuple(df[c].mean() for c in RATE)
def _scatter(df,c):
    r=df[RATE[0]].corr(df[c]) if len(df)>1 else float('nan')
    fig=px.scatter(df,x=RATE[0],y=c,hover_name='조사지역',hover_data=['시도'],labels={x:LABELS[x]+' (%)' for x in RATE},title=f'{LABELS[RATE[0]]}와 {LABELS[c]} (r={r:.2f}, n={len(df)})' if pd.notna(r) else f'{LABELS[c]} (r=계산 불가, n={len(df)})')
    fig.update_traces(marker=dict(color='#287f8e',size=7,opacity=.7)); fig.update_layout(template='plotly_white',height=350,margin=dict(l=20,r=15,t=60,b=25),font=dict(size=12)); return fig
def chart_health(df):return _scatter(df,RATE[1])
def chart_htn(df):return _scatter(df,RATE[2])
def group_table(df, full_df):
    if df.empty:return pd.DataFrame(columns=['집단',*RATE,'지역수'])
    threshold=full_df.groupby('연도')[RATE[0]].median(); g=df.copy(); g['집단']=['상위' if x>=threshold.loc[y] else '하위' for x,y in zip(g[RATE[0]],g['연도'])]; out=g.groupby('집단')[RATE].mean(); out['지역수']=g.groupby('집단').size();return out.reset_index()
def chart_group(df,full_df):
    g=group_table(df,full_df); fig=go.Figure()
    for c,color in zip(RATE[1:],['#225478','#73b4df']):
        fig.add_bar(x=g['집단'],y=g[c],name=LABELS[c],marker_color=color,text=[f'{x:.1f}%' for x in g[c]],textposition='outside')
    fig.update_layout(title='이용률 상·하위 집단의 건강지표 비교',barmode='group',template='plotly_white',height=310,yaxis=dict(title='비율 (%)',range=[0,100]),legend=dict(orientation='h',y=-.16),margin=dict(l=35,r=15,t=55,b=60),xaxis=dict(categoryorder='array',categoryarray=['하위','상위']));return fig

@st.cache_data
def load_data():
    return pd.read_csv(Path(__file__).with_name('merged.csv'),encoding='utf-8-sig')
df=load_data()
st.title('지역별 보건소 이용률은 지역 주민의 건강 수준과 어떤 관계가 있을까?')
st.caption('지역사회건강조사 · 2019 / 2022 · 연령표준화율 · 조사지역 단위 분석')
year=st.sidebar.selectbox('조사 연도',sorted(df['연도'].unique().tolist()),index=1)
regions=sorted(df['시도'].unique().tolist())
selected=st.sidebar.multiselect('시도 선택',regions,default=regions)
f=filter_data(df,year,selected)
if f.empty:
    st.warning('선택한 조건의 데이터가 없습니다. 시도를 선택해 주세요.'); st.stop()
st.caption(f'{year}년 · 분석 지역 {len(f)}개 · 지역별 비율의 산술평균')
for c,v,col in zip(RATE,kpi(f),st.columns(3)):
    col.metric('평균 '+LABELS[c],f'{v:.1f}%')
a,b=st.columns(2)
a.plotly_chart(chart_health(f),use_container_width=True)
b.plotly_chart(chart_htn(f),use_container_width=True)
st.plotly_chart(chart_group(f,df),use_container_width=True)
st.caption('집단 구분: 해당 연도 전체 지역 이용률 중앙값 이상은 상위, 미만은 하위. 지역 필터와 무관하게 기준을 유지합니다.')
with st.expander('상세 데이터 보기'):
    st.dataframe(f[KEY+RATE],use_container_width=True)
with st.expander('지표 정의 및 해석상 주의사항'):
    st.write('보건기관 이용률은 보건소·보건의료원, 보건지소, 건강생활지원센터, 보건진료소 이용 경험을 포함합니다. 주관적 건강인지율과 30세 이상 고혈압 진단 경험률은 각각 별도 건강지표입니다. 지역별 표준화율의 산술평균이며 전국 주민의 가중평균이 아닙니다. 지역 수준 상관관계는 개인의 인과관계를 입증하지 않습니다. 2019년과 2022년의 조사 환경 차이도 고려해야 합니다.')
    st.markdown('[출처: 질병관리청 2025 지역건강통계 한눈에 보기](https://chs.kdca.go.kr/chs/stats/statsMain.do)')
