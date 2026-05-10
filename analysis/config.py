import os

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(PROJECT_ROOT, "data")
WORK_DIR = DATA_DIR

if not os.path.exists(WORK_DIR):
    os.makedirs(WORK_DIR)

FIELD_NAMES = ["中心视场", "0.7视场", "边缘视场"]

MTF_RATING_THRESHOLDS = {
    "excellent": 0.3,
    "good": 0.2
}

RMS_RATING_THRESHOLDS = {
    "excellent": 10,
    "good": 20
}


def get_save_path(filename):
    """
    获取保存文件的完整路径
    
    Args:
        filename: 文件名
    
    Returns:
        完整的文件路径
    """
    return os.path.join(WORK_DIR, filename)


def save_to_file(filename, content, mode='w', encoding='utf-8'):
    """
    保存内容到 data 目录下的文件
    
    Args:
        filename: 文件名
        content: 文件内容
        mode: 写入模式，'w' 或 'a'
        encoding: 编码格式
    
    Returns:
        保存的完整路径，失败返回 None
    """
    try:
        file_path = get_save_path(filename)
        with open(file_path, mode, encoding=encoding) as f:
            f.write(content)
        print(f"✅ 文件已保存: {file_path}")
        return file_path
    except Exception as e:
        print(f"❌ 保存失败: {e}")
        return None


def save_binary(filename, content):
    """
    保存二进制内容到 data 目录
    
    Args:
        filename: 文件名
        content: 二进制内容
    
    Returns:
        保存的完整路径，失败返回 None
    """
    try:
        file_path = get_save_path(filename)
        with open(file_path, 'wb') as f:
            f.write(content)
        print(f"✅ 二进制文件已保存: {file_path}")
        return file_path
    except Exception as e:
        print(f"❌ 保存失败: {e}")
        return None