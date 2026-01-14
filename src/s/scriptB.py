import os, sys
# スクリプトの場所から2つ上のディレクトリ（プロジェクトルート）をパスに追加
current_dir = os.path.dirname(os.path.abspath(__file__))
project_root = os.path.abspath(os.path.join(current_dir, "../../"))
sys.path.append(project_root)

# パスを追加した後にインポートを行う
from sdk.ssm import SharedMemoryUser

if __name__ == "__main__":
    try:
        # 特定の名称を指定して利用を開始する
        user1 = SharedMemoryUser("data_area_1")
        data = user1.read()
        print(data)
        user1.write("Updated by Script B")
        data = user1.read()
        print(data)
        
        user2 = SharedMemoryUser("data_area_2")
        user2.read()
        
        user1.leave()
        user2.leave()
    except Exception as e:
        print(f"User: エラーが発生しました: {e}")