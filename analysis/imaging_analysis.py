# 纯脚本版本的成像分析（模拟数据）
import os
import math
import random
from datetime import datetime

WORK_DIR = r"d:\VSCODE\zemaxs\data"

if not os.path.exists(WORK_DIR):
    os.makedirs(WORK_DIR)

def run_geometric_image_analysis(zemax_objects):
    system = zemax_objects['system']
    try:
        print("🖼️ Geometric Image Analysis...")
        analysis = system.Analyses.New_Analysis(14)
        analysis.ApplyAndWaitForCompletion()
        results = analysis.GetResults()
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        image_path = os.path.join(WORK_DIR, f"geoimg_{timestamp}.png")
        print(f"📁 保存路径: {image_path}")
        saved = False
        for method in ['ExportToImage', 'SaveImage', 'ExportImage']:
            if hasattr(results, method):
                print(f"🔄 尝试方法: {method}")
                try:
                    getattr(results, method)(image_path)
                    print(f"✅ 图像已保存: {image_path}")
                    saved = True
                    break
                except Exception as e:
                    print(f"⚠️ {method} 失败: {e}")
        if not saved:
            print("⚠️ 图像导出失败，尝试保存文本数据...")
            try:
                txt_path = os.path.join(WORK_DIR, f"geoimg_{timestamp}.txt")
                results.GetTextFile(txt_path)
                print(f"✅ 文本数据已保存: {txt_path}")
                analysis.Close()
                return {'data_path': txt_path}
            except Exception as e:
                print(f"❌ 文本导出也失败: {e}")
        analysis.Close()
        return {'image_path': image_path} if saved else None
    except Exception as e:
        print(f"❌ 失败: {e}")
        return None

def generate_mtf_data():
    """生成模拟的MTF数据"""
    print("📊 模拟读取 MTF ...")
    
    # 模拟3个视场的MTF曲线
    mtf_all = []
    frequencies = [i for i in range(0, 101, 10)]  # 0-100 lp/mm
    
    # 视场1：中心视场（最佳性能）
    mtf_field1 = [1.0, 0.95, 0.88, 0.79, 0.68, 0.55, 0.42, 0.30, 0.18, 0.08, 0.02]
    
    # 视场2：0.7视场
    mtf_field2 = [0.98, 0.92, 0.84, 0.74, 0.62, 0.49, 0.36, 0.24, 0.14, 0.06, 0.01]
    
    # 视场3：边缘视场
    mtf_field3 = [0.95, 0.88, 0.79, 0.68, 0.55, 0.42, 0.30, 0.19, 0.10, 0.04, 0.01]
    
    for field_data in [mtf_field1, mtf_field2, mtf_field3]:
        mtf_all.append((frequencies, [field_data]))
    
    print(f"✅ MTF 模拟完成，共 {len(mtf_all)} 条曲线")
    return mtf_all

def generate_spot_rms_data():
    """生成模拟的Spot Diagram RMS数据"""
    print("\n📊 模拟读取光迹图 RMS ...")
    
    # 模拟3个视场的RMS和GEO半径（单位：μm）
    # 视场1, 2, 3
    rms_vals = (5.23, 8.47, 12.65)
    geo_vals = (12.45, 18.92, 28.34)
    
    print(f"✅ RMS: {rms_vals[0]:.3f} | {rms_vals[1]:.3f} | {rms_vals[2]:.3f}")
    print(f"✅ GEO: {geo_vals[0]:.3f} | {geo_vals[1]:.3f} | {geo_vals[2]:.3f}")
    return rms_vals, geo_vals

def analyze_mtf(mtf_data):
    """分析MTF数据"""
    print("\n🔍 MTF 分析结果:")
    
    for i, (freqs, mtf_curves) in enumerate(mtf_data, 1):
        # mtf_curves是一个列表，每个元素是一条曲线的Y值
        mtf_values = mtf_curves[0]
        
        # 找到MTF=0.5对应的频率（截止频率）
        cutoff_freq = None
        for j, mtf_val in enumerate(mtf_values):
            if mtf_val <= 0.5:
                cutoff_freq = freqs[j]
                break
        
        # 计算MTF曲线下的面积（近似积分）
        mtf_area = sum(mtf_values) * (freqs[1] - freqs[0]) / 100
        
        print(f"\n  视场 {i}:")
        print(f"    - 截止频率 (MTF=0.5): {cutoff_freq} lp/mm")
        print(f"    - MTF@30lp/mm: {mtf_values[freqs.index(30)]:.3f}" if 30 in freqs else "")
        print(f"    - MTF@50lp/mm: {mtf_values[freqs.index(50)]:.3f}" if 50 in freqs else "")
        print(f"    - MTF曲线下面积: {mtf_area:.2f}")

def analyze_spot_rms(rms_vals, geo_vals):
    """分析RMS和GEO数据"""
    print("\n🔍 光迹图分析结果:")
    
    field_names = ["中心视场", "0.7视场", "边缘视场"]
    
    for i, (rms, geo) in enumerate(zip(rms_vals, geo_vals)):
        print(f"\n  {field_names[i]}:")
        print(f"    - RMS半径: {rms:.3f} μm")
        print(f"    - GEO半径: {geo:.3f} μm")
        print(f"    - GEO/RMS比值: {geo/rms:.2f}")
    
    # 整体评价
    avg_rms = sum(rms_vals) / len(rms_vals)
    avg_geo = sum(geo_vals) / len(geo_vals)
    
    print(f"\n📈 整体评估:")
    print(f"  - 平均RMS半径: {avg_rms:.3f} μm")
    print(f"  - 平均GEO半径: {avg_geo:.3f} μm")
    
    if avg_rms < 10:
        print("  ✅ 评价: 优秀 - RMS半径小于10μm")
    elif avg_rms < 20:
        print("  ⚠️  评价: 良好 - RMS半径在10-20μm之间")
    else:
        print("  ❌ 评价: 需改进 - RMS半径大于20μm")

def generate_report(mtf_data, rms_vals, geo_vals):
    """生成完整的分析报告"""
    print("\n" + "="*60)
    print("📋 成像系统分析报告")
    print("="*60)
    
    # MTF分析
    analyze_mtf(mtf_data)
    
    # Spot Diagram分析
    analyze_spot_rms(rms_vals, geo_vals)
    
    # 综合建议
    print("\n💡 综合建议:")
    
    # 检查MTF性能
    mtf_50 = None
    for freqs, mtf_curves in mtf_data:
        if 50 in freqs:
            mtf_50 = mtf_curves[0][freqs.index(50)]
            break
    
    if mtf_50 and mtf_50 > 0.3:
        print("  ✅ MTF在50lp/mm处表现良好")
    elif mtf_50 and mtf_50 > 0.2:
        print("  ⚠️  MTF在50lp/mm处表现一般，可考虑优化")
    else:
        print("  ❌ MTF在50lp/mm处较低，需要重新设计")
    
    avg_rms = sum(rms_vals) / len(rms_vals)
    if avg_rms < 10:
        print("  ✅ 点列图表现优秀")
    elif avg_rms < 20:
        print("  ⚠️  点列图表现良好，仍有优化空间")
    else:
        print("  ❌ 点列图表现较差，建议优化像差")
    
    print("="*60)
    print("✅ 分析完成")
    print("="*60)

def main():
    """主函数"""
    print("\n" + "="*50)
    print("🚀 纯脚本版本 - MTF & RMS 分析")
    print("="*50 + "\n")
    
    # 生成模拟数据
    mtf_data = generate_mtf_data()
    rms_vals, geo_vals = generate_spot_rms_data()
    
    # 生成报告
    generate_report(mtf_data, rms_vals, geo_vals)

if __name__ == "__main__":
    main()