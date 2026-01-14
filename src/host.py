import time
from datetime import datetime
from SDK.sbbhost import SBBHost

def get_ts():
    return datetime.now().strftime("%H:%M:%S.%f")[:-3]

# ホストの設定
HOST_NAME = "SBB_MASTER"

print(f"[{get_ts()}] System: SBBホストを起動します。")
host = SBBHost(host_name=HOST_NAME)
print(f"[{get_ts()}] System: 受付窓口 '{HOST_NAME}' を展開しました。")

try:
    print(f"[{get_ts()}] System: クライアントの監視を開始します (Ctrl+Cで終了)")
    while True:
        # 新しく登録されたトピックがないか確認
        new_topics = host.scan_registry()
        
        for topic in new_topics:
            print(f"[{get_ts()}] Registry: 新しいトピックを検知しました -> {topic}")
            print(f"[{get_ts()}] Registry: 現在の管理対象 -> {list(host.managed_topics)}")
        
        # CPU負荷を抑えるための微小な待機（サイクル実行の合間）
        time.sleep(0.1)

except KeyboardInterrupt:
    print(f"\n[{get_ts()}] System: 終了信号を受信しました。")

finally:
    # 全てのリソースを解放
    print(f"[{get_ts()}] System: クリーンアップ・シーケンスを開始します...")
    host.terminate()
    print(f"[{get_ts()}] System: 全ての共有メモリをパージしました。正常終了します。")