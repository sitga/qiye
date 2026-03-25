# -*- coding: utf-8 -*-
"""
企业销售数据分析脚本
技术栈：Python + Pandas + Matplotlib
功能：数据处理、统计分析、可视化展示
"""

import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
from datetime import datetime, timedelta
import warnings

warnings.filterwarnings('ignore')

plt.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False


def generate_sample_data():
    """
    生成近半年的模拟销售数据
    返回包含销售员ID、客户ID、产品名称、销售数量、单价、销售日期、客户区域的DataFrame
    """
    np.random.seed(42)
    
    salespeople = ['S001', 'S002', 'S003', 'S004', 'S005', 'S006', 'S007', 'S008']
    customers = [f'C{str(i).zfill(3)}' for i in range(1, 51)]
    products = ['产品A', '产品B', '产品C', '产品D', '产品E']
    regions = ['华东', '华南', '华北', '西南', '西北', '东北']
    
    end_date = datetime.now()
    start_date = end_date - timedelta(days=180)
    
    n_records = 500
    dates = [start_date + timedelta(days=np.random.randint(0, 180)) for _ in range(n_records)]
    
    data = {
        '销售员ID': np.random.choice(salespeople, n_records),
        '客户ID': np.random.choice(customers, n_records),
        '产品名称': np.random.choice(products, n_records),
        '销售数量': np.random.randint(1, 50, n_records),
        '单价': np.random.uniform(100, 2000, n_records).round(2),
        '销售日期': dates,
        '客户区域': np.random.choice(regions, n_records)
    }
    
    df = pd.DataFrame(data)
    df['销售日期'] = pd.to_datetime(df['销售日期'])
    
    return df


def process_data(df):
    """
    数据处理模块
    1. 计算每条记录销售额（数量 × 单价）
    2. 按月份聚合生成月度销售额汇总表
    
    参数：
        df: 原始销售数据DataFrame
    返回：
        df: 添加销售额列的DataFrame
        monthly_summary: 月度销售额汇总表
    """
    df['销售额'] = df['销售数量'] * df['单价']
    
    df['月份'] = df['销售日期'].dt.to_period('M')
    
    monthly_summary = df.groupby('月份').agg({
        '销售额': 'sum',
        '销售数量': 'sum',
        '销售员ID': 'count'
    }).reset_index()
    monthly_summary.columns = ['月份', '月度销售额', '月度销售数量', '订单数']
    monthly_summary['月份'] = monthly_summary['月份'].astype(str)
    
    return df, monthly_summary


def analyze_by_region(df):
    """
    统计分析模块 - 区域销售额分析
    计算各区域销售额占比
    
    参数：
        df: 包含销售额的DataFrame
    返回：
        region_analysis: 区域销售额分析结果
    """
    region_analysis = df.groupby('客户区域').agg({
        '销售额': 'sum',
        '销售数量': 'sum',
        '销售员ID': 'count'
    }).reset_index()
    region_analysis.columns = ['区域', '销售额', '销售数量', '订单数']
    
    total_sales = region_analysis['销售额'].sum()
    region_analysis['销售额占比'] = (region_analysis['销售额'] / total_sales * 100).round(2)
    region_analysis = region_analysis.sort_values('销售额', ascending=False)
    
    return region_analysis


def analyze_top_salespeople(df):
    """
    统计分析模块 - Top销售员分析
    评选销售额Top3销售员并计算个人贡献度
    
    参数：
        df: 包含销售额的DataFrame
    返回：
        top_salespeople: Top销售员分析结果
    """
    salesperson_analysis = df.groupby('销售员ID').agg({
        '销售额': 'sum',
        '销售数量': 'sum',
        '客户ID': 'nunique'
    }).reset_index()
    salesperson_analysis.columns = ['销售员ID', '总销售额', '总销售数量', '客户数']
    
    total_sales = salesperson_analysis['总销售额'].sum()
    salesperson_analysis['贡献度(%)'] = (salesperson_analysis['总销售额'] / total_sales * 100).round(2)
    
    top_salespeople = salesperson_analysis.nlargest(3, '总销售额')
    
    return top_salespeople, salesperson_analysis


def visualize_monthly_trend(monthly_summary):
    """
    可视化模块 - 月度销售额趋势折线图
    
    适用场景：
        - 展示销售额随时间的变化趋势
        - 识别销售旺季和淡季
        - 评估销售目标的完成进度
    
    业务价值：
        - 帮助管理层了解销售整体走势
        - 为销售预测和资源调配提供依据
        - 及时发现异常波动并采取应对措施
    """
    fig, ax = plt.subplots(figsize=(12, 6))
    
    ax.plot(monthly_summary['月份'], monthly_summary['月度销售额'], 
            marker='o', linewidth=2, markersize=8, color='#2E86AB')
    
    ax.fill_between(monthly_summary['月份'], monthly_summary['月度销售额'], 
                    alpha=0.3, color='#2E86AB')
    
    for i, v in enumerate(monthly_summary['月度销售额']):
        ax.annotate(f'{v/10000:.1f}万', 
                   (monthly_summary['月份'].iloc[i], v),
                   textcoords="offset points", 
                   xytext=(0, 10), 
                   ha='center', fontsize=9)
    
    ax.set_xlabel('月份', fontsize=12)
    ax.set_ylabel('销售额（元）', fontsize=12)
    ax.set_title('月度销售额趋势分析', fontsize=14, fontweight='bold')
    ax.grid(True, linestyle='--', alpha=0.7)
    
    plt.xticks(rotation=45)
    plt.tight_layout()
    plt.savefig('月度销售额趋势.png', dpi=300, bbox_inches='tight')
    plt.show()
    
    print("\n【折线图适用场景与业务价值】")
    print("=" * 60)
    print("适用场景：")
    print("  1. 时间序列数据展示：清晰呈现销售额随时间的连续变化")
    print("  2. 趋势识别：帮助识别上升、下降或周期性波动趋势")
    print("  3. 异常检测：快速发现销售额的异常峰值或低谷")
    print("  4. 目标对比：可与销售目标线叠加，评估完成进度")
    print("\n业务价值：")
    print("  1. 决策支持：为管理层制定销售策略提供数据依据")
    print("  2. 资源调配：根据趋势预测合理安排库存和人员")
    print("  3. 绩效评估：评估销售团队月度表现")
    print("  4. 预警机制：及时发现销售下滑趋势并采取干预措施")
    print("=" * 60)


def visualize_funnel_analysis(df):
    """
    可视化模块 - 区域→产品→销售员销售额漏斗分析
    
    适用场景：
        - 多层级销售结构分析
        - 识别各层级的销售贡献
        - 发现销售漏斗中的瓶颈
    
    业务价值：
        - 帮助理解销售分布的层级结构
        - 为区域经理和产品经理提供决策依据
        - 优化销售资源配置和团队管理
    """
    fig, axes = plt.subplots(1, 3, figsize=(18, 6))
    
    region_sales = df.groupby('客户区域')['销售额'].sum().sort_values(ascending=False)
    colors_region = plt.cm.Blues(np.linspace(0.8, 0.4, len(region_sales)))
    bars1 = axes[0].barh(range(len(region_sales)), region_sales.values, color=colors_region)
    axes[0].set_yticks(range(len(region_sales)))
    axes[0].set_yticklabels(region_sales.index)
    axes[0].set_xlabel('销售额（元）')
    axes[0].set_title('区域销售额分布', fontweight='bold')
    for i, v in enumerate(region_sales.values):
        axes[0].text(v, i, f'{v/10000:.1f}万', va='center', fontsize=9)
    
    product_sales = df.groupby('产品名称')['销售额'].sum().sort_values(ascending=False)
    colors_product = plt.cm.Greens(np.linspace(0.8, 0.4, len(product_sales)))
    bars2 = axes[1].barh(range(len(product_sales)), product_sales.values, color=colors_product)
    axes[1].set_yticks(range(len(product_sales)))
    axes[1].set_yticklabels(product_sales.index)
    axes[1].set_xlabel('销售额（元）')
    axes[1].set_title('产品销售额分布', fontweight='bold')
    for i, v in enumerate(product_sales.values):
        axes[1].text(v, i, f'{v/10000:.1f}万', va='center', fontsize=9)
    
    salesperson_sales = df.groupby('销售员ID')['销售额'].sum().sort_values(ascending=False)
    colors_salesperson = plt.cm.Oranges(np.linspace(0.8, 0.4, len(salesperson_sales)))
    bars3 = axes[2].barh(range(len(salesperson_sales)), salesperson_sales.values, color=colors_salesperson)
    axes[2].set_yticks(range(len(salesperson_sales)))
    axes[2].set_yticklabels(salesperson_sales.index)
    axes[2].set_xlabel('销售额（元）')
    axes[2].set_title('销售员销售额分布', fontweight='bold')
    for i, v in enumerate(salesperson_sales.values):
        axes[2].text(v, i, f'{v/10000:.1f}万', va='center', fontsize=9)
    
    plt.suptitle('区域→产品→销售员 销售额漏斗分析', fontsize=14, fontweight='bold', y=1.02)
    plt.tight_layout()
    plt.savefig('销售漏斗分析.png', dpi=300, bbox_inches='tight')
    plt.show()
    
    print("\n【漏斗图适用场景与业务价值】")
    print("=" * 60)
    print("适用场景：")
    print("  1. 层级结构分析：展示从区域→产品→销售员的销售分布")
    print("  2. 贡献度识别：快速识别各层级的主要贡献者")
    print("  3. 瓶颈发现：发现销售分布不均衡的问题")
    print("  4. 资源配置：指导销售资源的合理分配")
    print("\n业务价值：")
    print("  1. 区域策略：识别高价值区域，优化区域资源投入")
    print("  2. 产品策略：发现明星产品，调整产品组合策略")
    print("  3. 人员管理：识别优秀销售员，制定激励政策")
    print("  4. 绩效考核：为多维度绩效考核提供数据支撑")
    print("=" * 60)


def visualize_region_pie(region_analysis):
    """
    可视化模块 - 区域销售额占比饼图
    """
    fig, ax = plt.subplots(figsize=(10, 8))
    
    colors = plt.cm.Set3(np.linspace(0, 1, len(region_analysis)))
    
    wedges, texts, autotexts = ax.pie(
        region_analysis['销售额'], 
        labels=region_analysis['区域'],
        autopct='%1.1f%%',
        colors=colors,
        explode=[0.05 if i == 0 else 0 for i in range(len(region_analysis))],
        shadow=True,
        startangle=90
    )
    
    ax.set_title('各区域销售额占比分析', fontsize=14, fontweight='bold')
    
    plt.tight_layout()
    plt.savefig('区域销售额占比.png', dpi=300, bbox_inches='tight')
    plt.show()


def main():
    """
    主函数：执行完整的销售数据分析流程
    """
    print("=" * 70)
    print("企业销售数据分析报告")
    print("分析周期：近半年")
    print("=" * 70)
    
    print("\n【步骤1】生成模拟销售数据...")
    df = generate_sample_data()
    print(f"  数据记录数：{len(df)} 条")
    print(f"  时间范围：{df['销售日期'].min().strftime('%Y-%m-%d')} 至 {df['销售日期'].max().strftime('%Y-%m-%d')}")
    
    print("\n【步骤2】数据处理...")
    df, monthly_summary = process_data(df)
    print("\n  月度销售额汇总表：")
    print(monthly_summary.to_string(index=False))
    
    print("\n【步骤3】区域销售额分析...")
    region_analysis = analyze_by_region(df)
    print("\n  各区域销售额占比：")
    print(region_analysis.to_string(index=False))
    
    print("\n【步骤4】Top销售员分析...")
    top_salespeople, all_salespeople = analyze_top_salespeople(df)
    print("\n  销售额Top3销售员：")
    print(top_salespeople.to_string(index=False))
    
    print(f"\n  Top3销售员合计贡献度：{top_salespeople['贡献度(%)'].sum():.2f}%")
    
    print("\n【步骤5】可视化分析...")
    
    print("\n  生成月度销售额趋势图...")
    visualize_monthly_trend(monthly_summary)
    
    print("\n  生成区域销售额占比图...")
    visualize_region_pie(region_analysis)
    
    print("\n  生成销售漏斗分析图...")
    visualize_funnel_analysis(df)
    
    print("\n" + "=" * 70)
    print("分析完成！图表已保存为PNG文件。")
    print("=" * 70)
    
    return df, monthly_summary, region_analysis, top_salespeople


if __name__ == '__main__':
    df, monthly_summary, region_analysis, top_salespeople = main()
