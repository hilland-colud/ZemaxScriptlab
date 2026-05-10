import os
import re
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from analysis.config import get_save_path


def get_spot_data_from_api(zemax_objects):
    """
    从 Zemax API 获取 Spot Diagram 数据
    
    Args:
        zemax_objects: Zemax 连接对象字典
    
    Returns:
        (rms_vals, geo_vals, text_content): 解析后的数据和原始文本
    """
    if not zemax_objects:
        print("❌ 未提供 Zemax 连接对象")
        return None, None, None
    
    system = zemax_objects['system']
    
    try:
        print("📊 读取 Spot Diagram 数据...")
        
        spot = system.Analyses.New_StandardSpot()
        spot.ApplyAndWaitForCompletion()
        
        results = spot.GetResults()
        
        export_path = os.path.join(os.environ['TEMP'], 'spot_export.txt')
        results.GetTextFile(export_path)
        
        with open(export_path, 'r', encoding='utf-16') as f:
            text = f.read()
        
        if os.path.exists(export_path):
            os.remove(export_path)
        
        spot.Close()
        
        rms = re.search(r'RMS\s+半径:\s+([\d.]+)\s+([\d.]+)\s+([\d.]+)', text)
        geo = re.search(r'GEO\s+半径:\s+([\d.]+)\s+([\d.]+)\s+([\d.]+)', text)
        
        if not rms:
            rms = re.search(r'RMS\s+radius:\s+([\d.]+)\s+([\d.]+)\s+([\d.]+)', text, re.IGNORECASE)
        if not geo:
            geo = re.search(r'GEO\s+radius:\s+([\d.]+)\s+([\d.]+)\s+([\d.]+)', text, re.IGNORECASE)
        
        if rms and geo:
            rms_vals = [float(x) for x in rms.groups()]
            geo_vals = [float(x) for x in geo.groups()]
            return rms_vals, geo_vals, text
        
        print("🔍 查找包含'半径'的行:")
        for line in text.split('\n'):
            if '半径' in line or 'radius' in line.lower():
                print(f"  {line[:200]}")
        
        return None, None, text
        
    except Exception as e:
        print(f"❌ Spot 数据获取失败: {e}")
        return None, None, None


def save_spot_data(rms_vals, geo_vals, text_content, export_file="spot_data.txt"):
    """
    保存 Spot 数据到文件
    
    Args:
        rms_vals: RMS 半径列表
        geo_vals: GEO 半径列表
        text_content: 原始文本内容
        export_file: 导出文件名
    """
    if not text_content:
        print("⚠️ 无内容可保存")
        return
    
    file_path = get_save_path(export_file)
    with open(file_path, 'w', encoding='utf-16') as f:
        f.write(text_content)
    print(f"✅ 数据已保存: {file_path}")
    return file_path


def run_spot_analysis(zemax_objects, export_file="spot_data.txt"):
    """
    运行完整的 Spot 分析
    
    Args:
        zemax_objects: Zemax 连接对象字典
        export_file: 导出文件名
    
    Returns:
        (rms_vals, geo_vals): RMS 和 GEO 半径列表
    """
    rms_vals, geo_vals, text = get_spot_data_from_api(zemax_objects)
    
    if rms_vals and text:
        save_spot_data(rms_vals, geo_vals, text, export_file)
        print(f"✅ RMS: {rms_vals}")
        print(f"✅ GEO: {geo_vals}")
    
    return rms_vals, geo_vals