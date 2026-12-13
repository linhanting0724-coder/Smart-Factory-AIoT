import sqlite3
import time
from html import escape
from pathlib import Path

import joblib
import pandas as pd
import plotly.express as px
import requests
import streamlit as st

st.set_page_config(page_title='Smart Factory AI', page_icon='🏭', layout='wide')
BASE = Path(__file__).resolve().parent
DB = BASE / 'data' / 'factory.db'
MODEL = BASE / 'models' / 'factory_model.joblib'
STATE = {'NORMAL': '正常', 'DEGRADING': '退化', 'ABNORMAL': '異常'}
COLORS = {'NORMAL': '#4adea4', 'DEGRADING': '#fbbf24', 'ABNORMAL': '#fb7185'}
NAMES = {'temperature': '溫度 (°C)', 'vibration': '震動 (mm/s)', 'current': '電流 (A)', 'rpm': '轉速 (RPM)'}
PALETTE = ['#38bdf8', '#a78bfa', '#34d399']

st.markdown('''<style>
:root {color-scheme:dark;}
.stApp, [data-testid="stAppViewContainer"], [data-testid="stMain"] {background:#0b1422;color:#e5edf7;}
[data-testid="stHeader"] {background:#0b1422;}
[data-testid="stSidebar"] {background:#111e30;border-right:1px solid #26384e;}
.stApp h1,.stApp h2,.stApp h3,.stApp p,.stApp label,.stApp [data-testid="stMarkdownContainer"] {color:#e5edf7;}
.stApp [data-testid="stCaptionContainer"] p {color:#a4b7cd;}
.block-container {max-width:1500px;padding-top:2.8rem;padding-bottom:2rem;}
[data-testid="stMetric"] {background:#132237;border:1px solid #2a405a;border-radius:12px;padding:14px;}
[data-testid="stMetricValue"] {color:#eaf5ff;font-size:clamp(1.2rem,2vw,2rem);}
[data-testid="stMetricLabel"] {color:#b4c6db;}
[data-testid="stVerticalBlockBorderWrapper"] {border-color:#2a405a;}
.stButton button,.stDownloadButton button {background:#1b3651;color:#eaf5ff;border:1px solid #385a79;}
.stButton button:hover,.stDownloadButton button:hover {border-color:#38bdf8;color:#7dd3fc;}
[data-baseweb="select"] > div,[data-baseweb="input"],[data-baseweb="textarea"] {background:#17283d;color:#eaf5ff;border-color:#38516a;}
[data-baseweb="popover"], [role="listbox"], [role="option"] {background:#17283d;color:#eaf5ff;}
[data-testid="stChatMessage"], [data-testid="stChatInput"], [data-testid="stBottomBlockContainer"] {background:#132237;color:#eaf5ff;}
[data-testid="stChatInput"] textarea {color:#eaf5ff;background:#132237;}
[data-testid="stAlert"] {background:#192d43;}
.sf-hero {background:linear-gradient(110deg,#132b43,#101d30);border:1px solid #2d4b66;border-radius:16px;padding:22px 26px;margin-bottom:18px;}
.sf-kicker {font-size:12px;letter-spacing:3px;color:#7dd3fc;font-weight:700;}
.sf-title {font-size:clamp(23px,3vw,36px);font-weight:750;color:#f0f7ff;margin:8px 0;}
.sf-sub {color:#b3c8dc;font-size:14px;}
.sf-card {background:#132237;border:1px solid #2a405a;border-top:3px solid var(--accent);border-radius:14px;padding:17px;min-height:270px;}
.sf-machine {font-size:23px;font-weight:750;color:#f0f7ff;}
.sf-state {color:var(--accent);font-weight:700;font-size:14px;margin:6px 0 14px;}
.sf-grid {display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:9px;}
.sf-cell {background:#0d1929;border-radius:8px;padding:10px;min-width:0;}
.sf-label {color:#a4b7cd;font-size:12px;}
.sf-value {color:#f0f7ff;font-size:clamp(17px,1.8vw,25px);font-weight:650;overflow-wrap:anywhere;}
.sf-unit {color:#a4b7cd;font-size:11px;display:block;}
.sf-risk {margin-top:15px;color:#b3c8dc;font-size:13px;}
.sf-track {background:#2a405a;height:7px;border-radius:8px;overflow:hidden;margin-top:8px;}
.sf-fill {height:100%;background:#38bdf8;border-radius:8px;}
</style>''', unsafe_allow_html=True)

@st.cache_resource
def load_model():
    return joblib.load(MODEL)

@st.cache_data
def load_data(dataset_id):
    with sqlite3.connect(DB.as_uri() + '?mode=ro', uri=True) as conn:
        return pd.read_sql_query('SELECT * FROM sensor_data WHERE simulation_id GLOB ? ORDER BY id', conn, params=(dataset_id + '_*',))


def style_chart(fig):
    fig.update_layout(template='plotly_dark', paper_bgcolor='#132237', plot_bgcolor='#132237', font_color='#dbeafe', margin=dict(l=25,r=25,t=55,b=35), legend_title_text='')
    return fig


def risk_text(row):
    if row.prediction == 'ABNORMAL':
        return '不適用（已異常）'
    if pd.isna(row.risk_score):
        return '無法取得分數'
    return f'{row.risk_score:.1%}'


def priority_groups(frame):
    groups = []
    for state in ('ABNORMAL', 'DEGRADING', 'NORMAL'):
        part = frame[frame.prediction == state]
        if state == 'ABNORMAL' and not part.empty:
            groups.append((state, sorted(part.machine_id.tolist()), '已判定異常；同級並列，需現場檢查確認嚴重度'))
        elif not part.empty:
            # Same state: compare available risk scores; equal scores share priority.
            for score, subset in part.sort_values('risk_score', ascending=False).groupby('risk_score', sort=False, dropna=False):
                reason = '風險分數無法取得' if pd.isna(score) else f'未來五輪風險分數 {score:.1%}'
                groups.append((state, sorted(subset.machine_id.tolist()), reason))
    return groups


def card_html(row):
    state = row.prediction
    cells = ''.join(f'<div class="sf-cell"><div class="sf-label">{label}</div><div class="sf-value">{value}</div><span class="sf-unit">{unit}</span></div>' for label,value,unit in [('溫度',f'{row.temperature:.1f}','°C'),('震動',f'{row.vibration:.2f}','mm/s'),('電流',f'{row.current:.2f}','A'),('轉速',f'{row.rpm:.0f}','RPM')])
    bar = '' if pd.isna(row.risk_score) else f'<div class="sf-track"><div class="sf-fill" style="width:{max(0,min(100,row.risk_score*100)):.2f}%"></div></div>'
    return f'<div class="sf-card" style="--accent:{COLORS.get(state,"#94a3b8")}"><div class="sf-machine">{escape(str(row.machine_id))}</div><div class="sf-state">● 模型判定：{STATE.get(state,state)}</div><div class="sf-grid">{cells}</div><div class="sf-risk">未來五輪異常風險分數<br><strong>{risk_text(row)}</strong>{bar}</div></div>'


if not DB.is_file() or not MODEL.is_file():
    st.error('找不到 data/factory.db 或 models/factory_model.joblib，請確認 app.py 位於專案最外層。')
    st.stop()
try:
    bundle = load_model()
    df = load_data(bundle['dataset_id'])
    model, risk_model, features = bundle['model'], bundle['risk_model'], bundle['features']
except Exception as e:
    st.error(f'資料或模型讀取失敗：{e}')
    st.stop()
if df.empty:
    st.error('找不到模型對應的模擬資料集。')
    st.stop()

st.sidebar.title('🏭 Smart Factory')
st.sidebar.caption('AIoT / SQLite / Random Forest / LLM')
page = st.sidebar.radio('系統功能', ['設備監控中心','歷史資料分析','AI 模型績效','AI 維護助手'])
batch = st.sidebar.selectbox('模擬批次', df.simulation_id.unique()[::-1], format_func=lambda x:'批次 '+x[-3:])
b = df[df.simulation_id == batch]
rounds = sorted(b.round_number.unique().tolist())
if st.session_state.get('active_batch') != batch:
    st.session_state.active_batch = batch
    st.session_state.playing = False
    st.session_state.round_control = rounds[0]
    st.session_state.pop('next_round', None)
if page != '設備監控中心':
    st.session_state.playing = False
    st.session_state.pop('next_round', None)
if 'next_round' in st.session_state:
    st.session_state.round_control = st.session_state.pop('next_round')
if st.session_state.get('round_control') not in rounds:
    st.session_state.round_control = rounds[0]


def pause():
    st.session_state.playing = False
    st.session_state.pop('next_round', None)


def play():
    if st.session_state.round_control == rounds[-1]:
        st.session_state.round_control = rounds[0]
    st.session_state.playing = True


def reset():
    pause()
    st.session_state.round_control = rounds[0]


r = st.sidebar.select_slider('模擬時間輪數', options=rounds, key='round_control', on_change=pause)
if page == '設備監控中心':
    a, c = st.sidebar.columns(2)
    if st.session_state.get('playing', False):
        a.button('⏸ 暫停', on_click=pause, use_container_width=True)
    else:
        a.button('▶ 播放', on_click=play, use_container_width=True)
    c.button('↺ 重設', on_click=reset, use_container_width=True)
    delay = st.sidebar.selectbox('播放間隔', [1,2,3], index=1, format_func=lambda x:f'{x} 秒／輪')
    st.sidebar.progress((rounds.index(r)+1)/len(rounds))
    st.sidebar.caption(f'第 {rounds.index(r)+1} / {len(rounds)} 輪')
st.sidebar.caption('歷史模擬資料回放｜非真實設備即時監控')
current = b[b.round_number == r].sort_values('machine_id').copy()
history = b[b.round_number <= r].sort_values(['machine_id','round_number'])
current['prediction'] = model.predict(current[features])
current['risk_score'] = float('nan')
eligible = current.prediction != 'ABNORMAL'
if eligible.any():
    current.loc[eligible,'risk_score'] = risk_model.predict_proba(current.loc[eligible,features])[:,list(risk_model.classes_).index(1)]
groups = priority_groups(current)

st.markdown(f'''<div class="sf-hero"><div class="sf-kicker">SMART FACTORY / AIoT LAB</div><div class="sf-title">智慧工廠預測性維護與決策輔助系統</div><div class="sf-sub">設備健康監控 · Random Forest 異常風險 · Ollama 本地 AI ｜ 模擬批次 {escape(str(batch[-3:]))} · 第 {r} 輪</div></div>''', unsafe_allow_html=True)

if page == '設備監控中心':
    for col,label,value in zip(st.columns(4), ['監控設備','感測資料','退化設備','異常設備'], [len(current),f'{len(df):,}',int((current.prediction=='DEGRADING').sum()),int((current.prediction=='ABNORMAL').sum())]):
        col.metric(label,value)
    st.subheader('設備健康狀態')
    for col, (_, row) in zip(st.columns(len(current)), current.iterrows()):
        col.markdown(card_html(row), unsafe_allow_html=True)
    st.caption('風險分數為模型輸出，並非經校準的真實故障機率；已判定異常的設備不適用。')
    if (current.prediction=='ABNORMAL').any():
        st.warning('異常警示：'+'、'.join(current.loc[current.prediction=='ABNORMAL','machine_id'])+'。建議優先檢查。')
    st.subheader('感測器歷史趨勢')
    cols = st.columns(2)
    for i,f in enumerate(features):
        fig = px.line(history,x='round_number',y=f,color='machine_id',markers=True,title=NAMES.get(f,f),labels={'round_number':'模擬輪數',f:NAMES.get(f,f),'machine_id':'機台'},color_discrete_sequence=PALETTE)
        cols[i%2].plotly_chart(style_chart(fig),use_container_width=True)

elif page == '歷史資料分析':
    st.subheader('SQLite 歷史感測資料')
    machine = st.selectbox('機台',['全部']+sorted(df.machine_id.unique().tolist()))
    filtered = df if machine=='全部' else df[df.machine_id==machine]
    st.metric('查詢筆數',f'{len(filtered):,}')
    st.dataframe(filtered,use_container_width=True,hide_index=True)
    st.plotly_chart(style_chart(px.pie(filtered,names='status',title='模擬設備狀態分布',color='status',color_discrete_map=COLORS,hole=.4)),use_container_width=True)
    st.download_button('下載 CSV',filtered.to_csv(index=False).encode('utf-8-sig'),'factory_data.csv','text/csv')

elif page == 'AI 模型績效':
    st.subheader('Random Forest 模型評估')
    for col,label,key in zip(st.columns(4),['狀態分類準確率','Macro F1','風險預測準確率','風險預測 F1'],['accuracy','f1','risk_accuracy','risk_f1']):
        col.metric(label,f'{bundle[key]:.2%}' if 'accuracy' in key else f'{bundle[key]:.4f}')
    fig = px.imshow(bundle['confusion_matrix'],x=bundle['labels'],y=bundle['labels'],text_auto=True,labels={'x':'預測狀態','y':'模擬真實標籤'},title='狀態分類混淆矩陣',color_continuous_scale='Blues')
    st.plotly_chart(style_chart(fig),use_container_width=True)
    importance = pd.DataFrame({'特徵':[NAMES.get(f,f) for f in features],'重要性':bundle['importance']}).sort_values('重要性')
    st.plotly_chart(style_chart(px.bar(importance,x='重要性',y='特徵',orientation='h',title='特徵重要性',color_discrete_sequence=['#38bdf8'])),use_container_width=True)
    st.info('以完整模擬批次進行 80/20 訓練與測試切分。結果僅代表模擬環境，不能直接推論真實工廠績效。')

else:
    st.subheader('🤖 AI 維護助手')
    st.caption('Ollama · qwen2.5:3b｜依據目前選定批次與輪數回答')
    context = current[['machine_id']+features+['prediction']].copy()
    context['prediction'] = context.prediction.map(STATE)
    context['未來五輪異常風險分數'] = current.apply(risk_text,axis=1)
    context = context.rename(columns={'machine_id':'機台','prediction':'模型判定',**NAMES})
    st.dataframe(context,use_container_width=True,hide_index=True)
    st.markdown('**系統維護優先順序（固定規則）**')
    priority_lines = []
    for i,(state,machines,reason) in enumerate(groups,1):
        line = f'{i}. {"、".join(machines)}｜{STATE[state]}｜{reason}'
        priority_lines.append(line)
        st.write(line)
    st.caption('先處理異常，再處理退化，最後正常；同狀態且有分數時依分數排序。已異常機台並列，不以缺失分數判斷嚴重度。')
    context_key = (batch,r)
    if st.session_state.get('context_key') != context_key:
        st.session_state.context_key = context_key
        st.session_state.messages = []
    if st.button('清除對話'):
        st.session_state.messages = []
    for msg in st.session_state.messages:
        with st.chat_message(msg['role']):
            st.write(msg['content'])
    q = st.chat_input('例如：目前哪台設備最需要維護？')
    if q:
        st.session_state.messages.append({'role':'user','content':q})
        with st.chat_message('user'):
            st.write(q)
        prompt = f'''你是智慧工廠維護分析助手。使用繁體中文簡潔回答。資料為模擬環境的單一輪快照，不是即時真實工廠。只使用提供的數據，不捏造數字、趨勢、連續異常輪數或故障原因。維護建議可以提出待檢查項目，但不得說成已確認故障。已異常的設備風險分數不適用，並非資料遺失或零風險。風險分數不是經校準的真實故障機率。維護優先順序必須遵守下方系統固定規則結果，並列者不可擅自排序。不能控制設備。若問題需要歷史資料或其他資訊，說明目前沒有提供。\n模擬批次：{batch}；輪數：{r}\n設備快照：\n{context.to_string(index=False)}\n系統維護優先順序：\n{chr(10).join(priority_lines)}'''
        with st.chat_message('assistant'):
            with st.spinner('本地 AI 分析中…'):
                try:
                    response = requests.post('http://127.0.0.1:11434/api/chat',json={'model':'qwen2.5:3b','messages':[{'role':'system','content':prompt}]+st.session_state.messages[-8:],'stream':False,'options':{'temperature':0.1}},timeout=180)
                    response.raise_for_status()
                    answer = response.json()['message']['content']
                except (requests.RequestException,KeyError,ValueError) as e:
                    answer = f'Ollama 回應失敗，請確認服務已啟動且模型已下載。錯誤：{e}'
                st.write(answer)
                st.session_state.messages.append({'role':'assistant','content':answer})
    st.caption('AI 生成內容可能有誤，請以設備表格及系統固定規則為準。')

st.divider()
st.caption('SMART FACTORY AI / SQLite · Random Forest · Ollama · Streamlit / 模擬研究原型')

# Full rerun playback; no background thread and no database writes.
if page == '設備監控中心' and st.session_state.get('playing',False):
    idx = rounds.index(r)
    if idx == len(rounds)-1:
        st.session_state.playing = False
        st.rerun()
    else:
        time.sleep(delay)
        st.session_state.next_round = rounds[idx+1]
        st.rerun()
