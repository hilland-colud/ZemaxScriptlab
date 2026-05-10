import os
from datetime import datetime

WORK_DIR = r"d:\VSCODE\zemaxs\data"

def save_system(zemax_objects):
    system = zemax_objects['system']
    system.Save()
    print("✅ 文件已保存")

def save_system_as(zemax_objects):
    system = zemax_objects['system']
    current_path = system.LastFileName if hasattr(system, 'LastFileName') and system.LastFileName else ""
    if current_path:
        base_name = os.path.basename(current_path)
    else:
        base_name = "untitled.zos"
    name_without_ext, ext = os.path.splitext(base_name)
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    new_name = f"{name_without_ext}_{timestamp}{ext}"
    new_path = os.path.join(WORK_DIR, new_name)
    system.SaveAs(new_path)
    print(f"✅ 文件已另存为: {new_path}")
    return new_path

def export_analysis_image(analysis, image_path):
    for method_name in ['ExportToImage', 'SaveImage', 'ExportImage', 'WriteImage']:
        if hasattr(analysis, method_name):
            try:
                method = getattr(analysis, method_name)
                if method_name == 'ExportToImage':
                    method(image_path, 1)
                else:
                    method(image_path)
                return True
            except:
                pass
    return False