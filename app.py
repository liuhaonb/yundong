import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta

def generate_sports_data(num_records=500):
    np.random.seed(42)
    
    end_date = datetime.now()
    start_date = end_date - timedelta(days=180)
    dates = [start_date + timedelta(days=np.random.randint(0, 180)) for _ in range(num_records)]
    
    sport_types = ['跑步', '游泳', '篮球', '足球', '羽毛球', '乒乓球', '瑜伽', '力量训练', '骑自行车', '登山']
    intensities = ['低强度', '中强度', '高强度']
    locations = ['健身房', '户外', '家中', '球场', '游泳馆', '公园']
    
    data = {
        '运动日期': dates,
        '运动类型': np.random.choice(sport_types, num_records),
        '运动时长(分钟)': np.random.randint(20, 120, num_records),
        '消耗卡路里': np.random.randint(100, 800, num_records),
        '平均心率': np.random.randint(90, 160, num_records),
        '运动强度': np.random.choice(intensities, num_records, p=[0.3, 0.5, 0.2]),
        '运动场地': np.random.choice(locations, num_records)
    }
    
    df = pd.DataFrame(data)
    df['运动日期'] = pd.to_datetime(df['运动日期']).dt.date
    df = df.sort_values('运动日期', ascending=False).reset_index(drop=True)
    
    return df

def main():
    st.set_page_config(
        page_title="运动健康数据统计分析看板",
        page_icon="🏃",
        layout="wide",
        initial_sidebar_state="expanded"
    )
    
    st.title("🏃 运动健康数据统计分析看板")
    st.markdown("---")
    
    df = generate_sports_data()
    
    with st.sidebar:
        st.header("🔍 数据筛选")
        st.markdown("---")
        
        st.subheader("📅 统计周期")
        min_date = df['运动日期'].min()
        max_date = df['运动日期'].max()
        
        date_option = st.selectbox(
            "选择统计周期",
            ["全部", "最近7天", "最近30天", "最近90天", "自定义日期"]
        )
        
        if date_option == "自定义日期":
            start_date = st.date_input("开始日期", min_date)
            end_date = st.date_input("结束日期", max_date)
        elif date_option == "最近7天":
            start_date = max_date - timedelta(days=7)
            end_date = max_date
        elif date_option == "最近30天":
            start_date = max_date - timedelta(days=30)
            end_date = max_date
        elif date_option == "最近90天":
            start_date = max_date - timedelta(days=90)
            end_date = max_date
        else:
            start_date = min_date
            end_date = max_date
        
        st.markdown("---")
        st.subheader("🏅 运动类型")
        sport_types = ['全部'] + sorted(df['运动类型'].unique().tolist())
        selected_sport = st.selectbox("选择运动类型", sport_types)
        
        st.markdown("---")
        st.subheader("💪 运动强度")
        intensities = ['全部'] + sorted(df['运动强度'].unique().tolist())
        selected_intensity = st.selectbox("选择运动强度", intensities)
        
        st.markdown("---")
        st.subheader("🔥 卡路里区间")
        min_cal = int(df['消耗卡路里'].min())
        max_cal = int(df['消耗卡路里'].max())
        cal_range = st.slider(
            "选择卡路里范围",
            min_value=min_cal,
            max_value=max_cal,
            value=(min_cal, max_cal)
        )
        
        st.markdown("---")
        st.subheader("📍 运动场地")
        locations = ['全部'] + sorted(df['运动场地'].unique().tolist())
        selected_location = st.selectbox("选择运动场地", locations)
    
    filtered_df = df.copy()
    filtered_df['运动日期'] = pd.to_datetime(filtered_df['运动日期']).dt.date
    filtered_df = filtered_df[
        (filtered_df['运动日期'] >= start_date) & 
        (filtered_df['运动日期'] <= end_date)
    ]
    
    if selected_sport != '全部':
        filtered_df = filtered_df[filtered_df['运动类型'] == selected_sport]
    
    if selected_intensity != '全部':
        filtered_df = filtered_df[filtered_df['运动强度'] == selected_intensity]
    
    filtered_df = filtered_df[
        (filtered_df['消耗卡路里'] >= cal_range[0]) & 
        (filtered_df['消耗卡路里'] <= cal_range[1])
    ]
    
    if selected_location != '全部':
        filtered_df = filtered_df[filtered_df['运动场地'] == selected_location]
    
    if filtered_df.empty:
        st.warning("⚠️ 没有符合筛选条件的数据，请调整筛选条件！")
        return
    
    st.subheader("📊 核心统计指标")
    col1, col2, col3, col4 = st.columns(4)
    
    total_duration = filtered_df['运动时长(分钟)'].sum()
    total_calories = filtered_df['消耗卡路里'].sum()
    avg_heart_rate = filtered_df['平均心率'].mean()
    total_sessions = len(filtered_df)
    
    with col1:
        st.metric(
            label="⏱️ 总运动时长",
            value=f"{total_duration // 60}小时{total_duration % 60}分钟",
            delta=f"共{total_sessions}次运动"
        )
    
    with col2:
        st.metric(
            label="🔥 总消耗卡路里",
            value=f"{total_calories:,} kcal",
            delta=f"约{total_calories / 7700:.1f}公斤脂肪"
        )
    
    with col3:
        st.metric(
            label="❤️ 平均心率",
            value=f"{avg_heart_rate:.0f} 次/分钟",
            delta="运动心率区间"
        )
    
    with col4:
        avg_duration = filtered_df['运动时长(分钟)'].mean()
        st.metric(
            label="📈 单次平均时长",
            value=f"{avg_duration:.0f} 分钟",
            delta=f"单次平均{filtered_df['消耗卡路里'].mean():.0f}卡路里"
        )
    
    st.markdown("---")
    
    chart_col1, chart_col2 = st.columns(2)
    
    with chart_col1:
        st.subheader("🏃‍♂️ 各运动类型时长统计")
        
        duration_by_sport = filtered_df.groupby('运动类型')['运动时长(分钟)'].sum().reset_index()
        duration_by_sport = duration_by_sport.sort_values('运动时长(分钟)', ascending=False)
        
        fig_bar = px.bar(
            duration_by_sport,
            x='运动类型',
            y='运动时长(分钟)',
            title='各运动类型总时长',
            color='运动类型',
            text_auto=True,
            color_discrete_sequence=px.colors.qualitative.Set3
        )
        fig_bar.update_layout(showlegend=False)
        st.plotly_chart(fig_bar, use_container_width=True)
    
    with chart_col2:
        st.subheader("📈 卡路里消耗趋势")
        
        filtered_df['运动日期_str'] = pd.to_datetime(filtered_df['运动日期']).dt.strftime('%Y-%m-%d')
        daily_calories = filtered_df.groupby('运动日期_str')['消耗卡路里'].sum().reset_index()
        daily_calories = daily_calories.sort_values('运动日期_str')
        
        fig_line = px.line(
            daily_calories,
            x='运动日期_str',
            y='消耗卡路里',
            title='每日卡路里消耗趋势',
            markers=True,
            color_discrete_sequence=['#FF6B6B']
        )
        fig_line.update_layout(xaxis_title='日期', yaxis_title='卡路里(kcal)')
        st.plotly_chart(fig_line, use_container_width=True)
    
    pie_col1, pie_col2 = st.columns(2)
    
    with pie_col1:
        st.subheader("💪 运动强度分布")
        
        intensity_counts = filtered_df['运动强度'].value_counts().reset_index()
        intensity_counts.columns = ['运动强度', '次数']
        
        intensity_order = {'低强度': 0, '中强度': 1, '高强度': 2}
        intensity_counts['排序'] = intensity_counts['运动强度'].map(intensity_order)
        intensity_counts = intensity_counts.sort_values('排序')
        
        colors = ['#98D8C8', '#F7DC6F', '#F1948A']
        
        fig_pie_intensity = px.pie(
            intensity_counts,
            values='次数',
            names='运动强度',
            title='运动强度占比',
            color='运动强度',
            color_discrete_map={
                '低强度': '#98D8C8',
                '中强度': '#F7DC6F',
                '高强度': '#F1948A'
            },
            hole=0.4
        )
        fig_pie_intensity.update_traces(textposition='inside', textinfo='percent+label')
        st.plotly_chart(fig_pie_intensity, use_container_width=True)
    
    with pie_col2:
        st.subheader("📍 运动场地分布")
        
        location_counts = filtered_df['运动场地'].value_counts().reset_index()
        location_counts.columns = ['运动场地', '次数']
        
        fig_pie_location = px.pie(
            location_counts,
            values='次数',
            names='运动场地',
            title='运动场地占比',
            color_discrete_sequence=px.colors.qualitative.Pastel,
            hole=0.4
        )
        fig_pie_location.update_traces(textposition='inside', textinfo='percent+label')
        st.plotly_chart(fig_pie_location, use_container_width=True)
    
    st.markdown("---")
    st.subheader("📋 运动明细数据")
    
    sort_option = st.selectbox(
        "选择排序方式",
        ["运动日期(降序)", "运动日期(升序)", "消耗卡路里(降序)", "消耗卡路里(升序)", 
         "运动时长(降序)", "运动时长(升序)", "平均心率(降序)", "平均心率(升序)",
         "运动强度(降序)", "运动强度(升序)"]
    )
    
    intensity_order = {'低强度': 0, '中强度': 1, '高强度': 2}
    
    if sort_option in ["运动强度(降序)", "运动强度(升序)"]:
        ascending = sort_option == "运动强度(升序)"
        display_df = filtered_df.copy()
        display_df['强度排序键'] = display_df['运动强度'].map(intensity_order)
        display_df = display_df.sort_values(by='强度排序键', ascending=ascending).reset_index(drop=True)
        display_df = display_df.drop(columns=['强度排序键'])
    else:
        sort_mapping = {
            "运动日期(降序)": ('运动日期', False),
            "运动日期(升序)": ('运动日期', True),
            "消耗卡路里(降序)": ('消耗卡路里', False),
            "消耗卡路里(升序)": ('消耗卡路里', True),
            "运动时长(降序)": ('运动时长(分钟)', False),
            "运动时长(升序)": ('运动时长(分钟)', True),
            "平均心率(降序)": ('平均心率', False),
            "平均心率(升序)": ('平均心率', True)
        }
        sort_col, ascending = sort_mapping[sort_option]
        display_df = filtered_df.sort_values(by=sort_col, ascending=ascending).reset_index(drop=True)
    
    display_df['序号'] = range(1, len(display_df) + 1)
    
    display_columns = ['序号', '运动日期', '运动类型', '运动时长(分钟)', '消耗卡路里', 
                       '平均心率', '运动强度', '运动场地']
    
    st.dataframe(
        display_df[display_columns],
        use_container_width=True,
        hide_index=True
    )
    
    st.markdown(f"**共 {len(display_df)} 条运动记录**")
    
    st.markdown("---")
    st.caption("💡 提示：可通过左侧侧边栏调整筛选条件，实时查看不同维度的运动数据分析")

if __name__ == "__main__":
    main()
