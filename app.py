"""
干燥模块·全班数据看板
Streamlit 实现 — 替代飞书看板，嵌入智慧职教
模拟30名学生数据，展示教案4的核心教学场景
"""
import streamlit as st
import pandas as pd
import numpy as np
import random

st.set_page_config(page_title="干燥模块·全班数据看板", page_icon="📊", layout="wide")
st.title("📊 干燥模块 · 全班数据看板")

# ——— 生成模拟数据 ———
@st.cache_data
def load_data():
    random.seed(42)
    np.random.seed(42)
    students = [f'学生{i:02d}' for i in range(1, 31)]

    # 干燥方案数据（60条：30人×2版）
    plans = []
    for s in students:
        for v in ['初版', '修正版']:
            if v == '初版':
                temp = random.randint(40, 80)
                time = random.randint(2, 24)
                thick = random.choice([3, 5, 8, 10])
            else:
                temp = random.randint(55, 65)
                time = random.randint(6, 10)
                thick = random.choice([5, 5, 5, 3, 8])
            retention = max(60, min(98, 130 - temp * 0.85 - thick * 0.5 + time * 0.2 + random.randint(-2, 2)))
            energy = '低' if temp >= 70 and time <= 6 else ('高' if temp <= 50 and time >= 12 else '中')
            water = '达标' if (temp >= 60 and time >= 6) or (temp >= 50 and time >= 10) else '不达标'
            plans.append({
                '学生': s, '方案版本': v, '温度': temp, '时间': time,
                '厚度': thick, '成分保留率': int(retention),
                '含水率': water, '能耗': energy
            })

    # 修正决策
    decisions = []
    for s in students:
        modified = random.random() < 0.78
        decisions.append({'学生': s, '是否修正': '是' if modified else '否'})

    return pd.DataFrame(plans), pd.DataFrame(decisions)

df_plans, df_decisions = load_data()

# ——— 顶部指标卡 ———
st.subheader("📈 课堂实时指标")
m1, m2, m3, m4 = st.columns(4)
total = len(df_decisions)
corrected = (df_decisions['是否修正'] == '是').sum()
m1.metric("📝 已提交方案", f"{total} 人", "100%")
m2.metric("✅ 已修正人数", f"{corrected} 人")
m3.metric("🔄 修正率", f"{corrected/total:.0%}", delta="试点78%", delta_color="off")
m4.metric("⭐ 成分保留率均值", f"{df_plans[df_plans['方案版本']=='修正版']['成分保留率'].mean():.0f}%",
          delta=f"{df_plans[df_plans['方案版本']=='修正版']['成分保留率'].mean() - df_plans[df_plans['方案版本']=='初版']['成分保留率'].mean():+.0f}% vs 初版")

st.divider()

# ——— 图表1：全班方案散点图 ———
col1, col2 = st.columns(2)
with col1:
    st.subheader("🔵 全班方案分布")
    st.caption("每个点 = 一个学生的方案 | 蓝色=初版  绿色=修正版")

    # 用plotly风格的散点图（纯matplotlib模拟）
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(figsize=(5, 4))
    for v, c, m in [('初版', '#4A90D9', 'o'), ('修正版', '#2E7D32', 's')]:
        d = df_plans[df_plans['方案版本'] == v]
        ax.scatter(d['成分保留率'], d['温度'], c=c, marker=m, label=v, alpha=0.7, s=60)
    ax.set_xlabel('成分保留率 (%)')
    ax.set_ylabel('温度 (℃)')
    ax.legend()
    ax.set_xlim(55, 100)
    ax.set_ylim(35, 85)
    ax.axhline(y=60, color='gray', linestyle='--', alpha=0.3, label='安全温度线(60℃)')
    ax.grid(True, alpha=0.3)
    st.pyplot(fig)
    st.caption("💡 修正版明显向低温高保留区域（左上角）聚集")

# ——— 图表2：温度分布 ———
with col2:
    st.subheader("📊 温度分布对比")
    st.caption("初版 vs 修正版的温度选择变化")

    fig2, ax2 = plt.subplots(figsize=(5, 4))
    bins = [40, 45, 50, 55, 60, 65, 70, 75, 80]
    for v, c in [('初版', '#4A90D9'), ('修正版', '#2E7D32')]:
        d = df_plans[df_plans['方案版本'] == v]
        ax2.hist(d['温度'], bins=bins, alpha=0.5, color=c, label=v, edgecolor='white')
    ax2.set_xlabel('温度 (℃)')
    ax2.set_ylabel('人数')
    ax2.legend()
    ax2.axvline(x=60, color='red', linestyle='--', alpha=0.5, label='安全温度线')
    ax2.grid(True, alpha=0.3)
    st.pyplot(fig2)
    st.caption("💡 修正版温度集中在55-65℃，远离危险高温区")

st.divider()

# ——— 图表3：TOP3 ———
st.subheader("🏆 TOP3 最优方案")
top3 = df_plans.nlargest(3, '成分保留率')
cols_top3 = st.columns(3)
for i, (_, row) in enumerate(top3.iterrows()):
    with cols_top3[i]:
        medal = ['🥇', '🥈', '🥉'][i]
        st.metric(
            f"{medal} {row['学生']} · {row['方案版本']}",
            f"保留率 {row['成分保留率']}%",
            delta=f"{row['温度']}℃ {row['时间']}h {row['厚度']}mm 能耗{row['能耗']}"
        )

st.divider()

# ——— 图表4：修正率详情 ———
st.subheader("📋 全班修正详情")
st.caption("绿色=已修正  灰色=未修正  |  修正率反映了学生"向群体智慧学习"的意愿")

corrected_list = df_decisions['是否修正'].value_counts()
cols_rest = st.columns(2)
with cols_rest[0]:
    st.metric("✅ 已修正", f"{corrected_list.get('是', 0)} 人")
with cols_rest[1]:
    st.metric("🔒 坚持原方案", f"{corrected_list.get('否', 0)} 人")

# 修正率进度条
st.progress(corrected / total, text=f"全班修正率: {corrected}/{total} = {corrected/total:.0%}  (试点数据: 78%)")

st.divider()
st.caption("📊 干燥模块·全班数据看板 | 数据来源：飞书多维表格 · 干燥方案与权衡论证 | 30名学生模拟数据")
