import streamlit as st
import akshare as ak
import pandas as pd
import datetime

# --- 页面基础设置 ---
st.set_page_config(page_title="ETF T+1 龙头监控室", layout="wide")

st.title("🚀 A股 ETF T+1 龙头战法监控室")
st.markdown("---")

# --- 侧边栏：策略参数 ---
st.sidebar.header("⚙️ 策略参数设置")
min_amount = st.sidebar.number_input("最小成交额 (亿)", value=5.0, step=0.5)
min_rate = st.sidebar.number_input("最小涨幅 (%)", value=3.0, step=0.5)
stop_loss_pct = st.sidebar.slider("止损比例 (%)", 1.0, 5.0, 2.0)
take_profit_pct = st.sidebar.slider("止盈预期 (%)", 3.0, 10.0, 5.0)

# --- 核心逻辑函数 ---
def get_dragon_etfs():
    with st.spinner('正在连接交易所数据，请稍候...'):
        try:
            # 使用新浪接口，通常云端连接更稳定
            df = ak.fund_etf_category_sina(symbol="ETF基金")
            
            # 数据清洗
            df = df[['symbol', 'name', 'trade', 'changepercent', 'amount']].copy()
            df.columns = ['代码', '名称', '最新价', '涨跌幅', '成交额']
            
            # 类型转换
            df['成交额'] = pd.to_numeric(df['成交额'], errors='coerce')
            df['涨跌幅'] = pd.to_numeric(df['涨跌幅'], errors='coerce')
            df['最新价'] = pd.to_numeric(df['最新价'], errors='coerce')
            
            # 筛选逻辑
            # 成交额单位转换：新浪原始数据是元，这里需要除以1亿
            condition = (df['成交额'] > min_amount * 100000000) & (df['涨跌幅'] > min_rate)
            results = df[condition].sort_values(by='成交额', ascending=False).head(10)
            
            return results
        except Exception as e:
            st.error(f"数据获取失败: {e}")
            return pd.DataFrame()

# --- 主界面 ---
st.info(f"💡 当前策略：寻找成交额 > {min_amount}亿 且 涨幅 > {min_rate}% 的强势品种")

if st.button("🔥 开始扫描市场 (点击刷新)", use_container_width=True):
    df_result = get_dragon_etfs()
    
    if not df_result.empty:
        st.success(f"扫描完成！发现 {len(df_result)} 个潜在龙头目标")
        
        # --- 针对每个结果计算交易计划 ---
        for index, row in df_result.iterrows():
            current_price = row['最新价']
            # 计算点位
            buy_price = current_price # 龙头战法通常现价追入
            stop_loss = round(current_price * (1 - stop_loss_pct/100), 3)
            take_profit = round(current_price * (1 + take_profit_pct/100), 3)
            amount_yi = round(row['成交额'] / 100000000, 2)
            
            # 卡片式展示
            with st.container():
                col1, col2, col3, col4 = st.columns([2, 2, 2, 3])
                with col1:
                    st.subheader(f"{row['名称']}")
                    st.caption(f"代码: {row['代码']}")
                with col2:
                    st.metric("当前涨幅", f"{row['涨跌幅']}%", delta=f"{row['涨跌幅']}%")
                with col3:
                    st.metric("成交额", f"{amount_yi} 亿")
                with col4:
                    st.markdown(f"""
                    **🎯 交易计划:**
                    - 🔵 **建议买入:** {buy_price}
                    - 🔴 **止损价格:** {stop_loss} (-{stop_loss_pct}%)
                    - 🟢 **止盈目标:** {take_profit} (+{take_profit_pct}%)
                    """)
                st.markdown("---")
    else:
        st.warning("当前没有发现符合条件的ETF。可能是市场情绪较弱，或处于非交易时间。")

st.caption("数据来源：新浪财经 | 免责声明：本工具仅供量化策略验证，不构成投资建议。")