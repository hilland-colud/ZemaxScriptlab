import os
from datetime import datetime
from .config import WORK_DIR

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
