#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
企业近半年销售数据分析
技术栈：Python + Pandas + Matplotlib
功能：
1. 数据处理：计算销售额、月度聚合
2. 统计分析：区域占比、Top3销售员
3. 可视化：月度趋势折线图、销售漏斗图
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from matplotlib import rcParams

# ==================== 配置Matplotlib中文显示 ====================
# 设置中文字体（支持Windows、macOS、Linux）
rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei', 'PingFang SC', 'Source Han Sans CN']
rcParams['axes.unicode_minus'] = False  # 解决负号显示问题
rcParams['figure.dpi'] = 120  # 设置图表分辨率
rcParams['figure.figsize'] = (10, 6)  # 设置默认图表大小

# ==================== 1. 生成模拟销售数据（近6个月） ====================
def generate_sales_data():
    """
    生成模拟的企业销售数据
    字段：销售员ID、客户ID、产品名称、销售数量、单价、销售日期、客户区域
    """
    np.random.seed(42)  # 设置随机种子保证可复现
    
    # 销售人员数据
    salesmen = [f'S{i:03d}' for i in range(1, 11)]  # 10个销售员
    
    # 客户数据（30个客户）
    customers = [f'C{i:04d}' for i in range(1, 31)]
    
    # 产品列表
    products = ['智能手机', '笔记本电脑', '平板电脑', '智能手表', 
                '蓝牙耳机', '移动电源', '手机壳', '数据线']
    
    # 区域列表
    regions = ['华东区', '华北区', '华南区', '西南区', '华中区', '西北区']
    
    # 生成近6个月的日期范围
    start_date = pd.Timestamp.now() - pd.DateOffset(months=6)
    end_date = pd.Timestamp.now()
    dates = pd.date_range(start=start_date, end=end_date, freq='D')
    
    # 生成数据条数（约1000条）
    n_records = 1000
    
    data = {
        '销售员ID': np.random.choice(salesmen, n_records),
        '客户ID': np.random.choice(customers, n_records),
        '产品名称': np.random.choice(products, n_records),
        '销售数量': np.random.randint(1, 20, n_records),
        '单价': np.random.choice([1999, 2999, 3999, 4999, 5999, 6999, 99, 199], n_records),
        '销售日期': np.random.choice(dates, n_records),
        '客户区域': np.random.choice(regions, n_records, p=[0.25, 0.2, 0.25, 0.1, 0.15, 0.05])
    }
    
    df = pd.DataFrame(data)
    print(f"生成数据完成，共 {len(df)} 条记录")
    print(f"数据时间范围：{df['销售日期'].min().strftime('%Y-%m-%d')} 至 {df['销售日期'].max().strftime('%Y-%m-%d')}")
    
    return df

# ==================== 2. 数据处理模块 ====================
def process_data(df):
    """
    数据处理：计算销售额、提取月份、生成月度汇总
    """
    # 2.1 计算每条记录的销售额（数量 × 单价）
    df['销售额'] = df['销售数量'] * df['单价']
    
    # 2.2 提取销售月份（用于月度聚合）
    df['销售月份'] = df['销售日期'].dt.to_period('M')  # 格式：YYYY-MM
    
    # 2.3 按月份聚合生成月度销售额汇总表
    monthly_summary = df.groupby('销售月份').agg({
        '销售额': ['sum', 'mean', 'count'],  # 总销售额、平均客单价、订单数
        '销售数量': 'sum'
    }).round(2)
    
    # 重命名列名
    monthly_summary.columns = ['总销售额', '平均客单价', '订单数', '总销售数量']
    monthly_summary = monthly_summary.reset_index()
    
    print("\n===== 数据处理完成 =====")
    print(f"总销售额：{df['销售额'].sum():,.2f} 元")
    print(f"总订单数：{len(df)} 单")
    
    return df, monthly_summary

# ==================== 3. 统计分析模块 ====================
def statistical_analysis(df):
    """
    统计分析：区域销售额占比、Top3销售员
    """
    # 3.1 各区域销售额占比
    region_sales = df.groupby('客户区域')['销售额'].sum().sort_values(ascending=False)
    region_percentage = (region_sales / region_sales.sum() * 100).round(2)
    
    region_df = pd.DataFrame({
        '销售额': region_sales,
        '占比(%)': region_percentage
    }).reset_index()
    
    # 3.2 各销售员销售额统计
    salesman_sales = df.groupby('销售员ID')['销售额'].sum().sort_values(ascending=False)
    
    # 3.3 评选销售额Top3销售员
    top3_salesmen = salesman_sales.head(3)
    total_sales = salesman_sales.sum()
    top3_contribution = (top3_salesmen / total_sales * 100).round(2)
    
    top3_df = pd.DataFrame({
        '销售额': top3_salesmen,
        '贡献度(%)': top3_contribution
    }).reset_index()
    
    # 计算Top3总贡献度
    top3_total_contribution = top3_contribution.sum().round(2)
    
    print("\n===== 统计分析结果 =====")
    print("\n1. 各区域销售额占比：")
    print(region_df.to_string(index=False))
    
    print(f"\n2. 销售额Top3销售员（总贡献度：{top3_total_contribution}%）：")
    print(top3_df.to_string(index=False))
    
    return region_df, top3_df, top3_total_contribution

# ==================== 4. 可视化模块 ====================
def create_visualizations(df, monthly_summary, region_df, top3_df):
    """
    创建可视化图表：
    1. 折线图：月度销售额趋势
    2. 漏斗图：区域→产品→销售员销售额分布
    """
    
    # ==================== 4.1 折线图：月度销售额趋势 ====================
    def plot_monthly_trend():
        fig, ax1 = plt.subplots(figsize=(12, 7))
        
        # 转换月份格式为字符串
        months = monthly_summary['销售月份'].astype(str)
        
        # 左侧Y轴：总销售额（柱状图）
        bars = ax1.bar(months, monthly_summary['总销售额'], color='skyblue', alpha=0.7, label='月度销售额')
        ax1.set_xlabel('销售月份', fontsize=12)
        ax1.set_ylabel('销售额（元）', fontsize=12, color='skyblue')
        ax1.tick_params(axis='y', labelcolor='skyblue')
        
        # 在柱状图上添加数值标签
        for bar in bars:
            height = bar.get_height()
            ax1.text(bar.get_x() + bar.get_width()/2., height,
                    f'{height/10000:.1f}万',
                    ha='center', va='bottom', fontsize=10)
        
        # 右侧Y轴：订单数（折线图）
        ax2 = ax1.twinx()
        line, = ax2.plot(months, monthly_summary['订单数'], color='orange', marker='o', linewidth=2, label='订单数')
        ax2.set_ylabel('订单数（单）', fontsize=12, color='orange')
        ax2.tick_params(axis='y', labelcolor='orange')
        
        # 添加数据标签
        for x, y in zip(months, monthly_summary['订单数']):
            ax2.text(x, y, str(y), ha='center', va='bottom', fontsize=9)
        
        # 图表标题和图例
        plt.title('近6个月销售额与订单数趋势图', fontsize=14, pad=20)
        lines1, labels1 = ax1.get_legend_handles_labels()
        lines2, labels2 = ax2.get_legend_handles_labels()
        ax1.legend(lines1 + lines2, labels1 + labels2, loc='upper left')
        
        plt.grid(True, alpha=0.3)
        plt.tight_layout()
        plt.savefig('月度销售额趋势图.png', dpi=300, bbox_inches='tight')
        print("\n折线图「月度销售额趋势图.png」已保存")
    
    # ==================== 4.2 漏斗图：区域→产品→销售员销售额分布 ====================
    def plot_sales_funnel():
        # 计算各层级的总销售额
        # 层级1：总销售额
        total_sales = df['销售额'].sum()
        
        # 层级2：Top3区域
        top_regions = region_df.head(3)['销售额'].sum()
        
        # 层级3：Top5产品
        product_sales = df.groupby('产品名称')['销售额'].sum().sort_values(ascending=False)
        top_products = product_sales.head(5).sum()
        
        # 层级4：Top3销售员
        top_salesmen = top3_df['销售额'].sum()
        
        # 漏斗层级数据
        funnel_levels = ['总销售额', 'Top3区域', 'Top5产品', 'Top3销售员']
        funnel_values = [total_sales, top_regions, top_products, top_salesmen]
        funnel_percentages = [100] + [(v/total_sales*100).round(1) for v in funnel_values[1:]]
        
        # 创建漏斗图
        fig, ax = plt.subplots(figsize=(10, 8))
        
        # 设置颜色渐变
        colors = ['#1f77b4', '#ff7f0e', '#2ca02c', '#d62728']
        
        # 计算每个梯形的宽度（从上到下逐渐变窄）
        max_width = 0.8
        heights = 0.8 / len(funnel_levels)
        
        for i, (level, value, pct, color) in enumerate(zip(funnel_levels, funnel_values, funnel_percentages, colors)):
            # 计算当前层级的宽度
            width = max_width * (value / total_sales)
            left = (1 - width) / 2
            bottom = 0.8 - (i + 1) * heights
            
            # 绘制梯形（使用多边形）
            rect = plt.Rectangle((left, bottom), width, heights * 0.9, color=color, alpha=0.7)
            ax.add_patch(rect)
            
            # 添加文本标签
            ax.text(0.5, bottom + heights/2,
                    f'{level}\n{value/10000:.1f}万\n({pct}%)',
                    ha='center', va='center', fontsize=11, weight='bold')
        
        ax.set_xlim(0, 1)
        ax.set_ylim(0, 0.9)
        ax.set_xticks([])
        ax.set_yticks([])
        plt.title('销售漏斗图：区域→产品→销售员销售额分布', fontsize=14, pad=20)
        
        # 移除边框
        ax.spines['top'].set_visible(False)
        ax.spines['right'].set_visible(False)
        ax.spines['bottom'].set_visible(False)
        ax.spines['left'].set_visible(False)
        
        plt.tight_layout()
        plt.savefig('销售漏斗图.png', dpi=300, bbox_inches='tight')
        print("漏斗图「销售漏斗图.png」已保存")
    
    # 执行可视化
    print("\n===== 生成可视化图表 =====")
    plot_monthly_trend()
    plot_sales_funnel()
    
    # 显示图表（可选）
    # plt.show()

# ==================== 5. 结果导出模块 ====================
def export_results(df, monthly_summary, region_df, top3_df):
    """
    导出分析结果到Excel文件
    """
    with pd.ExcelWriter('销售数据分析结果.xlsx', engine='openpyxl') as writer:
        # 原始数据（带销售额）
        df.to_excel(writer, sheet_name='原始销售数据', index=False)
        # 月度汇总
        monthly_summary.to_excel(writer, sheet_name='月度销售额汇总', index=False)
        # 区域分析
        region_df.to_excel(writer, sheet_name='区域销售额分析', index=False)
        # Top3销售员
        top3_df.to_excel(writer, sheet_name='Top3销售员分析', index=False)
    
    print("\n===== 结果导出完成 =====")
    print("分析结果已保存到「销售数据分析结果.xlsx」")

# ==================== 主函数 ====================
def main():
    print("=" * 60)
    print("企业近半年销售数据分析系统")
    print("=" * 60)
    
    # 1. 生成数据
    df = generate_sales_data()
    
    # 2. 数据处理
    df, monthly_summary = process_data(df)
    
    # 3. 统计分析
    region_df, top3_df, top3_contribution = statistical_analysis(df)
    
    # 4. 可视化
    create_visualizations(df, monthly_summary, region_df, top3_df)
    
    # 5. 导出结果
    export_results(df, monthly_summary, region_df, top3_df)
    
    print("\n" + "=" * 60)
    print("数据分析完成！已生成以下文件：")
    print("1. 销售数据分析结果.xlsx - 完整分析报告")
    print("2. 月度销售额趋势图.png - 月度趋势可视化")
    print("3. 销售漏斗图.png - 销售分布漏斗图")
    print("=" * 60)

if __name__ == "__main__":
    main()

# ==================== 图表适用场景与业务价值说明 ====================
"""
【折线图：月度销售额趋势】
适用场景：
- 展示销售数据随时间变化的趋势
- 分析销售淡旺季规律
- 监测销售目标完成进度
- 对比同期数据（如同比、环比）

业务价值：
- 帮助管理层把握整体销售走势
- 识别销售波动原因（如促销活动效果、季节性因素）
- 为库存规划、生产安排提供数据支持
- 辅助制定下月/季度销售策略

【漏斗图：区域→产品→销售员销售额分布】
适用场景：
- 展示销售转化路径（从整体到局部的层层筛选）
- 分析各层级（区域→产品→销售员）的贡献占比
- 识别销售瓶颈环节
- 评估重点市场/产品/人员的集中度

业务价值：
- 直观展现销售资源分配效率
- 帮助识别高贡献/低贡献环节
- 为市场拓展、产品策略、人员优化提供方向
- 支持销售资源向高价值领域倾斜
"""
