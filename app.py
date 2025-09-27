
import streamlit as st
import pandas as pd
import plotly.graph_objects as go
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from io import BytesIO
from datetime import datetime

st.set_page_config(page_title="AI Health Dashboard", layout="centered")

st.markdown("""
<style>
.card {border:1px solid #e5e7eb; border-radius:12px; padding:16px; margin-bottom:14px; background:#ffffff;}
.card-header {font-weight:600; margin-bottom:10px;}
.summary {background:#e6f4ea; border:0; padding:18px; border-radius:12px;}
.muted {color:#6b7280; font-size:0.9rem;}
.suggest {background:#fff7ed; border-left:6px solid #fdba74; padding:12px; border-radius:8px; margin-bottom:8px;}
.metric {text-align:center;}
.metric h2 {margin:6px 0 0 0;}
</style>
""", unsafe_allow_html=True)

st.title("AI Health Dashboard")
col_a, col_b = st.columns([1,1])
with col_a:
    date_str = st.date_input("Date", value=datetime(2024,5,4))
with col_b:
    user = st.selectbox("User", ["User 1","User 2","User 3"], index=0)

st.markdown("---")

@st.cache_data
def load_data(file):
    if file is None:
        df = pd.read_csv("sample_data.csv")
    else:
        df = pd.read_csv(file)
    df["date"] = pd.to_datetime(df["date"])
    df = df.sort_values("date")
    return df

uploaded = st.file_uploader("Upload Data (CSV)", type=["csv"], label_visibility="collapsed")
df = load_data(uploaded)

avg_steps = int(df["steps"].tail(7).mean())
avg_sleep = round(df["sleep_hours"].tail(7).mean(), 1)
avg_hr = int(df["avg_hr"].tail(7).mean())
weight_delta = df["weight_delta_kg"].iloc[-1]

st.markdown('<div class="card summary">', unsafe_allow_html=True)
s1, s2, s3, s4 = st.columns(4)
with s1:
    st.markdown('<div class="metric muted">Average Steps</div>', unsafe_allow_html=True)
    st.markdown(f"<h2>{avg_steps:,}</h2>", unsafe_allow_html=True)
with s2:
    st.markdown('<div class="metric muted">Average Sleep</div>', unsafe_allow_html=True)
    st.markdown(f"<h2>{avg_sleep} h</h2>", unsafe_allow_html=True)
with s3:
    st.markdown('<div class="metric muted">Average Heart Rate</div>', unsafe_allow_html=True)
    st.markdown(f"<h2>{avg_hr} bpm</h2>", unsafe_allow_html=True)
with s4:
    st.markdown('<div class="metric muted">Weight Change</div>', unsafe_allow_html=True)
    st.markdown(f"<h2>{weight_delta:+.1f} kg</h2>", unsafe_allow_html=True)
st.markdown('</div>', unsafe_allow_html=True)

st.markdown('<div class="card">', unsafe_allow_html=True)
st.markdown('<div class="card-header">Health Data Trends</div>', unsafe_allow_html=True)

c1, c2, c3 = st.columns([2,1,1])

with c1:
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=df["date"], y=df["steps"], mode="lines+markers", name="Steps"))
    fig.add_trace(go.Scatter(x=df["date"], y=df["calories"], mode="lines+markers", name="Calories"))
    fig.update_layout(margin=dict(l=10,r=10,t=10,b=10), height=220, legend=dict(orientation="h"))
    st.plotly_chart(fig, use_container_width=True)

with c2:
    bar = go.Figure()
    bar.add_trace(go.Bar(x=df["date"].dt.strftime("%m-%d"), y=df["sleep_hours"], name="Sleep (h)"))
    bar.update_layout(margin=dict(l=10,r=10,t=10,b=10), height=220, showlegend=False)
    st.plotly_chart(bar, use_container_width=True)

with c3:
    latest_stress = float(df["stress"].iloc[-1])
    gauge = go.Figure(go.Indicator(
        mode="gauge+number",
        value=latest_stress*100,
        number={'suffix':"%"},
        gauge={
            'axis': {'range': [0,100]},
            'bar': {'thickness': 0.25},
            'steps': [
                {'range': [0,40], 'color': "#d1fae5"},
                {'range': [40,70], 'color': "#fde68a"},
                {'range': [70,100], 'color': "#fecaca"},
            ],
        }))
    gauge.update_layout(margin=dict(l=10,r=10,t=10,b=10), height=220)
    st.plotly_chart(gauge, use_container_width=True)

st.markdown('</div>', unsafe_allow_html=True)

st.markdown('<div class="card">', unsafe_allow_html=True)
st.markdown('<div class="card-header">AI-Powered Suggestions</div>', unsafe_allow_html=True)

last3_sleep = df["sleep_hours"].tail(3).mean()
baseline_steps = df["steps"].iloc[:-7].mean() if len(df) > 7 else df["steps"].mean()
recent_steps = df["steps"].tail(7).mean()
delta_steps_pct = (recent_steps - baseline_steps) / baseline_steps * 100 if baseline_steps else 0

st.markdown(f'<div class="suggest">① 최근 3일 평균 수면 시간이 {last3_sleep:.1f}시간이에요. 이번 주는 취침 시간을 30분 앞당겨 보세요.</div>', unsafe_allow_html=True)

if delta_steps_pct < -10:
    st.markdown(f'<div class="suggest">② 걸음 수가 평소보다 {abs(delta_steps_pct):.0f}% 감소했어요. 점심 시간에 10분 산책을 추가해 보세요.</div>', unsafe_allow_html=True)
else:
    st.markdown(f'<div class="suggest">② 걸음 수가 안정적이에요. 주말에 가벼운 하이킹으로 활동량을 늘려보세요.</div>', unsafe_allow_html=True)

st.markdown('</div>', unsafe_allow_html=True)

st.markdown('<div class="card">', unsafe_allow_html=True)
st.markdown('<div class="card-header">Report Management</div>', unsafe_allow_html=True)

col_btn = st.columns(3)

def build_pdf(df, avg_steps, avg_sleep, avg_hr, weight_delta, latest_stress, last3_sleep, delta_steps_pct):
    buf = BytesIO()
    c = canvas.Canvas(buf, pagesize=A4)
    w, h = A4
    y = h - 50
    c.setFont("Helvetica-Bold", 16)
    c.drawString(40, y, "AI Health Report")
    c.setFont("Helvetica", 11)
    y -= 25
    c.drawString(40, y, f"Date: {pd.to_datetime(df['date'].iloc[-1]).strftime('%Y-%m-%d')}")
    y -= 20
    c.drawString(40, y, f"Average Steps (7d): {avg_steps:,}")
    y -= 18
    c.drawString(40, y, f"Average Sleep (7d): {avg_sleep} h")
    y -= 18
    c.drawString(40, y, f"Average Heart Rate (7d): {avg_hr} bpm")
    y -= 18
    c.drawString(40, y, f"Weight Change: {weight_delta:+.1f} kg")
    y -= 18
    c.drawString(40, y, f"Latest Stress: {latest_stress*100:.0f}%")
    y -= 28
    c.setFont("Helvetica-Bold", 12)
    c.drawString(40, y, "AI Suggestions")
    c.setFont("Helvetica", 11)
    y -= 18
    c.drawString(40, y, f"- 최근 3일 평균 수면: {last3_sleep:.1f}h → 취침 30분 앞당기기 권장")
    y -= 16
    if delta_steps_pct < -10:
        c.drawString(40, y, f"- 걸음 수 {abs(delta_steps_pct):.0f}% 감소 → 점심 10분 산책 추가")
    else:
        c.drawString(40, y, "- 활동량 유지 → 주말 가벼운 하이킹 추천")
    c.showPage()
    c.save()
    buf.seek(0)
    return buf

with col_btn[0]:
    if st.button("Save as PDF"):
        pdf = build_pdf(df, avg_steps, avg_sleep, avg_hr, weight_delta, latest_stress, last3_sleep, delta_steps_pct)
        st.download_button("Download Report PDF", data=pdf, file_name="health_report.pdf", mime="application/pdf")
with col_btn[1]:
    st.link_button("Email Report", "mailto:?subject=AI Health Report&body=Attached%20your%20health%20report.")
with col_btn[2]:
    st.caption("Upload Data는 상단 업로드 컴포넌트를 이용하세요.")
st.markdown('</div>', unsafe_allow_html=True)
