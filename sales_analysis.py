"""
企业销售数据分析系统
基于 Python + Pandas + Matplotlib 技术栈
功能：数据处理、统计分析、可视化展示
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from matplotlib import font_manager
import warnings
warnings.filterwarnings('ignore')

# ==================== 配置中文显示 ====================
def setup_chinese_font():
    """配置matplotlib支持中文显示"""
    # 尝试设置中文字体
    chinese_fonts = ['SimHei', 'Microsoft YaHei', 'SimSun', 'Arial Unicode MS', 'WenQuanYi Micro Hei']
    font_found = False
    
    for font_name in chinese_fonts:
        try:
            plt.rcParams['font.sans-serif'] = [font_name]
            plt.rcParams['axes.unicode_minus'] = False  # 解决负号显示问题
            # 测试字体是否可用
            fig, ax = plt.subplots(figsize=(1, 1))
            ax.text(0.5, 0.5, '测试', fontsize=12)
            plt.close(fig)
            print(f"✓ 成功设置中文字体: {font_name}")
            font_found = True
            break
        except:
            continue
    
    if not font_found:
        print("⚠ 警告：未找到合适的中文字体，图表中文可能显示为方框")
        print("  建议安装 SimHei 或 Microsoft YaHei 字体")
    
    return font_found

# ==================== 1. 创建模拟销售数据 ====================
def generate_sales_data(start_date='2024-10-01', end_date='2025-03-31', n_records=1000):
    """
    生成模拟销售数据
    
    参数:
        start_date: 数据起始日期
        end_date: 数据结束日期
        n_records: 记录数量
    
    返回:
        DataFrame: 包含销售员ID、客户ID、产品名称、销售数量、单价、销售日期、客户区域的销售数据
    """
    np.random.seed(42)  # 设置随机种子确保结果可复现
    
    # 定义数据维度
    salespeople = [f'SP{str(i).zfill(3)}' for i in range(1, 21)]  # 20位销售员
    customers = [f'C{str(i).zfill(4)}' for i in range(1, 201)]   # 200个客户
    products = ['笔记本电脑', '智能手机', '平板电脑', '智能手表', '无线耳机', '智能音箱', '显示器', '键盘鼠标套装']
    regions = ['华东', '华南', '华北', '华中', '西南', '西北', '东北']
    
    # 生成日期范围
    date_range = pd.date_range(start=start_date, end=end_date, freq='D')
    
    # 生成数据
    data = []
    for _ in range(n_records):
        record = {
            '销售员ID': np.random.choice(salespeople),
            '客户ID': np.random.choice(customers),
            '产品名称': np.random.choice(products),
            '销售数量': np.random.randint(1, 50),
            '单价': np.random.choice([299, 599, 1299, 2499, 3999, 5999, 8999, 12999]),
            '销售日期': np.random.choice(date_range),
            '客户区域': np.random.choice(regions, p=[0.25, 0.20, 0.18, 0.12, 0.10, 0.08, 0.07])  # 华东华南占比更高
        }
        data.append(record)
    
    df = pd.DataFrame(data)
    print(f"✓ 成功生成 {len(df)} 条销售记录")
    print(f"  数据时间范围: {df['销售日期'].min().strftime('%Y-%m-%d')} 至 {df['销售日期'].max().strftime('%Y-%m-%d')}")
    return df

# ==================== 2. 数据处理 ====================
def process_sales_data(df):
    """
    处理销售数据：计算销售额，按月份聚合
    
    参数:
        df: 原始销售数据DataFrame
    
    返回:
        tuple: (处理后的DataFrame, 月度销售额汇总表)
    """
    # 计算每条记录的销售额
    df['销售额'] = df['销售数量'] * df['单价']
    
    # 提取年月信息
    df['年月'] = df['销售日期'].dt.to_period('M')
    df['月份'] = df['销售日期'].dt.month
    df['年份'] = df['销售日期'].dt.year
    
    # 按月份聚合生成月度销售额汇总表
    monthly_summary = df.groupby('年月').agg({
        '销售额': 'sum',
        '销售数量': 'sum',
        '销售员ID': 'nunique',  # 活跃销售员数
        '客户ID': 'nunique'     # 活跃客户数
    }).reset_index()
    
    monthly_summary.columns = ['年月', '月度销售额', '月度销量', '活跃销售员数', '活跃客户数']
    monthly_summary['年月_str'] = monthly_summary['年月'].astype(str)
    
    print("\n" + "="*60)
    print("【月度销售额汇总表】")
    print("="*60)
    print(monthly_summary.to_string(index=False))
    
    return df, monthly_summary

# ==================== 3. 统计分析 ====================
def analyze_sales_data(df):
    """
    统计分析：区域销售额占比、Top3销售员
    
    参数:
        df: 处理后的销售数据DataFrame
    
    返回:
        tuple: (区域销售统计, 销售员排名)
    """
    total_sales = df['销售额'].sum()
    
    # 各区域销售额统计
    region_stats = df.groupby('客户区域').agg({
        '销售额': 'sum',
        '销售数量': 'sum',
        '客户ID': 'nunique'
    }).reset_index()
    
    region_stats['销售额占比'] = (region_stats['销售额'] / total_sales * 100).round(2)
    region_stats['平均客单价'] = (region_stats['销售额'] / region_stats['客户ID']).round(2)
    region_stats = region_stats.sort_values('销售额', ascending=False)
    
    print("\n" + "="*60)
    print("【各区域销售额占比分析】")
    print("="*60)
    for _, row in region_stats.iterrows():
        print(f"  {row['客户区域']}: ¥{row['销售额']:,.0f} ({row['销售额占比']}%)")
    
    # 销售员排名统计
    salesperson_stats = df.groupby('销售员ID').agg({
        '销售额': 'sum',
        '销售数量': 'sum',
        '客户ID': 'nunique'
    }).reset_index()
    
    salesperson_stats['个人贡献度'] = (salesperson_stats['销售额'] / total_sales * 100).round(2)
    salesperson_stats = salesperson_stats.sort_values('销售额', ascending=False)
    
    # 评选Top3销售员
    top3_salespeople = salesperson_stats.head(3)
    
    print("\n" + "="*60)
    print("【销售额 Top 3 销售员】")
    print("="*60)
    for i, (_, row) in enumerate(top3_salespeople.iterrows(), 1):
        print(f"  第{i}名: {row['销售员ID']}")
        print(f"    销售额: ¥{row['销售额']:,.0f}")
        print(f"    个人贡献度: {row['个人贡献度']}%")
        print(f"    服务客户数: {row['客户ID']} 人")
        print(f"    总销量: {row['销售数量']} 件")
        print()
    
    return region_stats, salesperson_stats

# ==================== 4. 可视化 - 月度销售额趋势折线图 ====================
def plot_monthly_trend(monthly_summary):
    """
    绘制月度销售额趋势折线图
    
    适用场景与业务价值：
    - 适用场景：展示时间序列数据的趋势变化，适合观察销售的季节性波动、增长趋势
    - 业务价值：
      1. 帮助管理层快速识别销售高峰期和低谷期
      2. 支持销售预测和库存规划决策
      3. 评估营销活动效果（对比活动前后趋势）
      4. 发现异常波动，及时排查问题
    """
    fig, ax = plt.subplots(figsize=(12, 6))
    
    x = range(len(monthly_summary))
    y = monthly_summary['月度销售额'] / 10000  # 转换为万元
    
    # 绘制折线
    ax.plot(x, y, marker='o', linewidth=2.5, markersize=8, color='#2E86AB', label='月度销售额')
    
    # 填充区域
    ax.fill_between(x, y, alpha=0.3, color='#2E86AB')
    
    # 添加数据标签
    for i, (xi, yi) in enumerate(zip(x, y)):
        ax.annotate(f'{yi:.1f}万', 
                   xy=(xi, yi), 
                   xytext=(0, 10), 
                   textcoords='offset points',
                   ha='center', fontsize=10, color='#333')
    
    # 设置标题和标签
    ax.set_title('月度销售额趋势分析', fontsize=16, fontweight='bold', pad=20)
    ax.set_xlabel('月份', fontsize=12)
    ax.set_ylabel('销售额（万元）', fontsize=12)
    ax.set_xticks(x)
    ax.set_xticklabels(monthly_summary['年月_str'], rotation=45)
    ax.grid(True, alpha=0.3, linestyle='--')
    ax.legend(loc='upper left')
    
    # 添加趋势线
    z = np.polyfit(x, y, 1)
    p = np.poly1d(z)
    ax.plot(x, p(x), "r--", alpha=0.8, linewidth=1.5, label=f'趋势线 (斜率: {z[0]:.2f})')
    ax.legend(loc='upper left')
    
    plt.tight_layout()
    plt.savefig('monthly_trend.png', dpi=150, bbox_inches='tight')
    print("✓ 月度销售额趋势图已保存: monthly_trend.png")
    plt.show()

# ==================== 5. 可视化 - 漏斗图展示层级分布 ====================
def plot_sales_funnel(df):
    """
    绘制销售漏斗图：展示区域→产品→销售员的销售额分布
    
    适用场景与业务价值：
    - 适用场景：展示多层级数据的逐级筛选和转化情况
    - 业务价值：
      1. 区域维度：识别核心销售区域，优化区域资源分配
      2. 产品维度：发现明星产品和滞销产品，指导产品策略
      3. 销售员维度：评估团队绩效，识别培训需求
      4. 漏斗形态反映各层级的转化效率，帮助发现瓶颈环节
    """
    fig, axes = plt.subplots(1, 3, figsize=(18, 8))
    
    # ===== 第一层：区域销售额分布 =====
    region_data = df.groupby('客户区域')['销售额'].sum().sort_values(ascending=True)
    colors_region = plt.cm.Blues(np.linspace(0.4, 0.9, len(region_data)))
    
    ax1 = axes[0]
    bars1 = ax1.barh(region_data.index, region_data.values / 10000, color=colors_region)
    ax1.set_title('区域销售额分布', fontsize=14, fontweight='bold', pad=15)
    ax1.set_xlabel('销售额（万元）', fontsize=11)
    
    # 添加数值标签
    for bar, value in zip(bars1, region_data.values):
        ax1.text(value/10000 + 1, bar.get_y() + bar.get_height()/2, 
                f'{value/10000:.1f}万', va='center', fontsize=9)
    
    # ===== 第二层：产品销售额分布 =====
    product_data = df.groupby('产品名称')['销售额'].sum().sort_values(ascending=True)
    colors_product = plt.cm.Greens(np.linspace(0.4, 0.9, len(product_data)))
    
    ax2 = axes[1]
    bars2 = ax2.barh(product_data.index, product_data.values / 10000, color=colors_product)
    ax2.set_title('产品销售额分布', fontsize=14, fontweight='bold', pad=15)
    ax2.set_xlabel('销售额（万元）', fontsize=11)
    
    # 添加数值标签
    for bar, value in zip(bars2, product_data.values):
        ax2.text(value/10000 + 1, bar.get_y() + bar.get_height()/2, 
                f'{value/10000:.1f}万', va='center', fontsize=9)
    
    # ===== 第三层：Top10销售员销售额分布 =====
    salesperson_data = df.groupby('销售员ID')['销售额'].sum().sort_values(ascending=True).tail(10)
    colors_sales = plt.cm.Oranges(np.linspace(0.4, 0.9, len(salesperson_data)))
    
    ax3 = axes[2]
    bars3 = ax3.barh(salesperson_data.index, salesperson_data.values / 10000, color=colors_sales)
    ax3.set_title('Top 10 销售员销售额分布', fontsize=14, fontweight='bold', pad=15)
    ax3.set_xlabel('销售额（万元）', fontsize=11)
    
    # 添加数值标签
    for bar, value in zip(bars3, salesperson_data.values):
        ax3.text(value/10000 + 0.5, bar.get_y() + bar.get_height()/2, 
                f'{value/10000:.1f}万', va='center', fontsize=9)
    
    plt.suptitle('销售漏斗分析：区域 → 产品 → 销售员', fontsize=16, fontweight='bold', y=1.02)
    plt.tight_layout()
    plt.savefig('sales_funnel.png', dpi=150, bbox_inches='tight')
    print("✓ 销售漏斗分析图已保存: sales_funnel.png")
    plt.show()

# ==================== 6. 附加可视化 - 综合仪表盘 ====================
def plot_dashboard(df, monthly_summary, region_stats, salesperson_stats):
    """
    绘制综合数据仪表盘
    """
    fig = plt.figure(figsize=(16, 12))
    
    # 创建子图布局
    gs = fig.add_gridspec(3, 3, hspace=0.3, wspace=0.3)
    
    # ===== 1. 关键指标卡片 =====
    ax_kpi = fig.add_subplot(gs[0, :])
    ax_kpi.axis('off')
    
    total_sales = df['销售额'].sum()
    total_orders = len(df)
    total_customers = df['客户ID'].nunique()
    avg_order_value = total_sales / total_orders
    
    kpi_text = f"""
    ┌─────────────────────────────────────────────────────────────────────────────────────┐
    │  总销售额: ¥{total_sales:,.0f}        订单总数: {total_orders:,}        客户总数: {total_customers}        平均客单价: ¥{avg_order_value:,.0f}  │
    └─────────────────────────────────────────────────────────────────────────────────────┘
    """
    ax_kpi.text(0.5, 0.5, kpi_text, transform=ax_kpi.transAxes, fontsize=12,
                verticalalignment='center', horizontalalignment='center',
                fontfamily='monospace', bbox=dict(boxstyle='round', facecolor='#f0f0f0', alpha=0.8))
    ax_kpi.set_title('核心指标概览', fontsize=14, fontweight='bold', pad=10)
    
    # ===== 2. 区域销售额占比饼图 =====
    ax_pie = fig.add_subplot(gs[1, 0])
    colors = plt.cm.Set3(np.linspace(0, 1, len(region_stats)))
    wedges, texts, autotexts = ax_pie.pie(region_stats['销售额'], 
                                          labels=region_stats['客户区域'],
                                          autopct='%1.1f%%',
                                          colors=colors,
                                          startangle=90)
    ax_pie.set_title('区域销售额占比', fontsize=12, fontweight='bold')
    
    # ===== 3. 月度销售额柱状图 =====
    ax_bar = fig.add_subplot(gs[1, 1:])
    x = range(len(monthly_summary))
    bars = ax_bar.bar(x, monthly_summary['月度销售额'] / 10000, color='#3498db', alpha=0.8)
    ax_bar.set_title('月度销售额对比', fontsize=12, fontweight='bold')
    ax_bar.set_xlabel('月份')
    ax_bar.set_ylabel('销售额（万元）')
    ax_bar.set_xticks(x)
    ax_bar.set_xticklabels(monthly_summary['年月_str'], rotation=45)
    
    # 添加数值标签
    for bar, value in zip(bars, monthly_summary['月度销售额']):
        ax_bar.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 1,
                   f'{value/10000:.1f}', ha='center', va='bottom', fontsize=9)
    
    # ===== 4. Top5 销售员 =====
    ax_top5 = fig.add_subplot(gs[2, :2])
    top5 = salesperson_stats.head(5)
    bars = ax_top5.barh(top5['销售员ID'], top5['销售额'] / 10000, color='#e74c3c', alpha=0.8)
    ax_top5.set_title('Top 5 销售员业绩', fontsize=12, fontweight='bold')
    ax_top5.set_xlabel('销售额（万元）')
    
    for bar, value in zip(bars, top5['销售额']):
        ax_top5.text(value/10000 + 0.5, bar.get_y() + bar.get_height()/2,
                    f'{value/10000:.1f}万', va='center', fontsize=9)
    
    # ===== 5. 产品销售分布 =====
    ax_product = fig.add_subplot(gs[2, 2])
    product_sales = df.groupby('产品名称')['销售额'].sum().sort_values(ascending=False)
    bars = ax_product.bar(range(len(product_sales)), product_sales.values / 10000, 
                         color='#2ecc71', alpha=0.8)
    ax_product.set_title('产品销售额排名', fontsize=12, fontweight='bold')
    ax_product.set_xticks(range(len(product_sales)))
    ax_product.set_xticklabels(product_sales.index, rotation=45, ha='right', fontsize=8)
    ax_product.set_ylabel('销售额（万元）')
    
    plt.suptitle('企业销售数据综合分析仪表盘', fontsize=16, fontweight='bold', y=0.98)
    plt.savefig('sales_dashboard.png', dpi=150, bbox_inches='tight')
    print("✓ 综合数据仪表盘已保存: sales_dashboard.png")
    plt.show()

# ==================== 主程序 ====================
def main():
    """主函数：执行完整的销售数据分析流程"""
    print("="*70)
    print("           企业销售数据分析系统")
    print("="*70)
    
    # 配置中文显示
    setup_chinese_font()
    
    # 1. 生成模拟数据
    print("\n【步骤1】生成模拟销售数据...")
    df = generate_sales_data(n_records=1500)
    
    # 2. 数据处理
    print("\n【步骤2】数据处理...")
    df, monthly_summary = process_sales_data(df)
    
    # 3. 统计分析
    print("\n【步骤3】统计分析...")
    region_stats, salesperson_stats = analyze_sales_data(df)
    
    # 4. 可视化展示
    print("\n【步骤4】生成可视化图表...")
    print("-"*60)
    
    # 折线图 - 月度销售额趋势
    print("\n>>> 折线图：月度销售额趋势")
    print("适用场景：展示时间序列数据的趋势变化，适合观察销售的季节性波动、增长趋势")
    print("业务价值：")
    print("  1. 帮助管理层快速识别销售高峰期和低谷期")
    print("  2. 支持销售预测和库存规划决策")
    print("  3. 评估营销活动效果（对比活动前后趋势）")
    print("  4. 发现异常波动，及时排查问题")
    plot_monthly_trend(monthly_summary)
    
    # 漏斗图 - 层级分布
    print("\n>>> 漏斗图：区域→产品→销售员销售额分布")
    print("适用场景：展示多层级数据的逐级筛选和转化情况")
    print("业务价值：")
    print("  1. 区域维度：识别核心销售区域，优化区域资源分配")
    print("  2. 产品维度：发现明星产品和滞销产品，指导产品策略")
    print("  3. 销售员维度：评估团队绩效，识别培训需求")
    print("  4. 漏斗形态反映各层级的转化效率，帮助发现瓶颈环节")
    plot_sales_funnel(df)
    
    # 综合仪表盘
    print("\n>>> 综合数据仪表盘")
    plot_dashboard(df, monthly_summary, region_stats, salesperson_stats)
    
    # 输出数据摘要
    print("\n" + "="*70)
    print("                     分析完成！")
    print("="*70)
    print("\n生成的文件：")
    print("  1. monthly_trend.png - 月度销售额趋势图")
    print("  2. sales_funnel.png - 销售漏斗分析图")
    print("  3. sales_dashboard.png - 综合数据仪表盘")
    print("\n数据摘要：")
    print(f"  • 分析时间范围: {df['销售日期'].min().strftime('%Y年%m月%d日')} - {df['销售日期'].max().strftime('%Y年%m月%d日')}")
    print(f"  • 总销售额: ¥{df['销售额'].sum():,.0f}")
    print(f"  • 总订单数: {len(df):,}")
    print(f"  • 销售员人数: {df['销售员ID'].nunique()}")
    print(f"  • 客户人数: {df['客户ID'].nunique()}")
    print("="*70)

if __name__ == "__main__":
    main()
