import win32com.client
import pythoncom
import time
import os

def init_com():
    try:
        pythoncom.CoInitialize()
    except:
        pass

def check_zemax_running():
    """检查Zemax是否正在运行"""
    try:
        import psutil
        for proc in psutil.process_iter():
            try:
                if 'zemax' in proc.name().lower() or 'optics' in proc.name().lower():
                    return True
            except:
                pass
    except ImportError:
        pass
    
    # 备选方法：检查COM对象
    try:
        test = win32com.client.GetObject(None, cLType=win32com.client.CLSIDFromProgID("ZOSAPI.ZOSAPI_Connection"))
        return True
    except:
        pass
    
    return False

def check_zemax_installed():
    """检查Zemax是否已安装"""
    # 检查常见安装路径
    paths = [
        r"C:\Program Files\Zemax OpticStudio",
        r"C:\Program Files (x86)\Zemax OpticStudio",
        r"D:\Program Files\Zemax OpticStudio",
        os.environ.get('PROGRAMFILES', '') + "\\Zemax OpticStudio"
    ]
    
    for path in paths:
        if os.path.exists(path):
            return True, path
    
    return False, None

def connect_to_zemax():
    init_com()
    
    print("\n🔍 开始 Zemax 连接诊断...")
    
    # 1. 检查COM组件
    print("\n1️⃣ 检查 ZOS-API COM组件...")
    try:
        test = win32com.client.Dispatch("ZOSAPI.ZOSAPI_Connection")
        print("   ✅ COM组件可用")
    except Exception as e:
        print(f"   ❌ COM组件不可用: {e}")
        print("   💡 请确保 Zemax OpticStudio 已正确安装")
        return None
    
    # 2. 检查Zemax进程
    print("\n2️⃣ 检查 Zemax 进程...")
    is_running, run_status = check_zemax_running(), ""
    
    if is_running:
        print("   ✅ Zemax 正在运行")
    else:
        print("   ⚠️ 未检测到 Zemax 进程")
        print("   💡 请启动 Zemax OpticStudio 后重试")
    
    # 3. 检查Zemax安装
    print("\n3️⃣ 检查 Zemax 安装...")
    installed, install_path = check_zemax_installed()
    if installed:
        print(f"   ✅ 找到安装路径: {install_path}")
    else:
        print("   ⚠️ 未找到 Zemax 安装路径")
    
    # 4. 尝试连接
    print("\n4️⃣ 尝试建立连接...")
    
    if not is_running:
        print("   ⏭️ 跳过连接尝试（Zemax未运行）")
        return None
    
    try:
        connection = win32com.client.Dispatch("ZOSAPI.ZOSAPI_Connection")
        print("   ✅ ZOSAPI_Connection 对象已创建")
        
        app = None
        
        # 优先尝试 Standalone 模式
        print("   🔗 尝试 Standalone 连接...")
        try:
            app = connection.ConnectAsStandalone(0)
            print("   ✅ ConnectAsStandalone 成功")
        except:
            print("   🔄 尝试扩展模式...")
            try:
                app = connection.ConnectAsExtension(0)
                print("   ✅ ConnectAsExtension 成功")
            except Exception as ext_err:
                print(f"   ⚠️ 扩展模式失败: {ext_err}")
        
        if not app:
            print("   ❌ 所有连接方式均失败")
            return None
        
        # 即使获取 system 失败，也返回 app 对象
        try:
            system = app.PrimarySystem
        except:
            system = None
        
        print("\n✅✅✅ 连接成功！ ✅✅✅")
        
        if system:
            try:
                print(f"   系统标题: {system.Title}")
            except:
                pass
            try:
                print(f"   镜头文件: {system.LastFile}")
            except:
                pass
        else:
            print("   💡 请在 Zemax 中打开镜头文件以获取系统信息")
        
        return {'connection': connection, 'app': app, 'system': system}
            
    except Exception as e:
        print(f"   ❌ 连接失败: {e}")
        print("\n💡 故障排除建议:")
        print("   1. 确保 Zemax OpticStudio 已启动")
        print("   2. 在 Zemax 中打开一个 .zmx 镜头文件")
        print("   3. 重启 Zemax 和本程序")

if __name__ == "__main__":
    print("🚀 正在连接Zemax...")
    result = connect_to_zemax()
    if result:
        conn = result['connection']
        print(f"系统对象: {result['system']}")
        print("\n🔄 保持连接中... (输入 quit 退出)")
        try:
            while True:
                cmd = input().strip().lower()
                if cmd == 'quit':
                    print("\n🔴 正在断开连接...")
                    break
        except KeyboardInterrupt:
            print("\n👋 已退出")
        finally:
            conn = None
            print("✅ 连接已断开")