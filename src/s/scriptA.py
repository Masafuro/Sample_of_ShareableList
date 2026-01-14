import os, sys
# スクリプトの場所から2つ上のディレクトリ（プロジェクトルート）をパスに追加
current_dir = os.path.dirname(os.path.abspath(__file__))
project_root = os.path.abspath(os.path.join(current_dir, "../../"))
sys.path.append(project_root)

from sdk.ssm import SharedMemoryOwner
from sdk.ssm import SharedMemoryUser


if __name__ == "__main__":

    owner = SharedMemoryOwner()
    try:
        # 複数の領域をリスト管理下におく
        owner.create_region("data_area_1", 1024)
        owner.create_region("data_area_2", 512)
        
        print("Owner: 全領域を確立しました。スクリプトBを起動してアクセスしてください。")
        input("すべての領域を破棄して終了するにはEnterを押してください...")
    finally:
        owner.shutdown_all()