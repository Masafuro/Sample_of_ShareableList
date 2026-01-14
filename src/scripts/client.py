import time
from datetime import datetime
from multiprocessing import shared_memory

# タイムスタンプを生成する補助関数
def get_ts():
    return datetime.now().strftime("%H:%M:%S.%f")[:-3]

# 1. 既存の共有メモリに接続
try:
    shm = shared_memory.SharedMemory(name='sbb_shm', create=False)
    print(f"[{get_ts()}] Client: 共有メモリ 'sbb_shm' に接続しました。")
    
    # 2. データの書き込み
    message = "Hello SBB"
    # バイト列に変換して書き込み
    shm.buf[:len(message)] = message.encode('utf-8')
    print(f"[{get_ts()}] Client: メッセージ '{message}' の書き込みを完了しました。")
    
    # 3. 接続を解除
    shm.close()
    print(f"[{get_ts()}] Client: 接続を終了しました。")

except FileNotFoundError:
    print(f"[{get_ts()}] Error: 共有メモリが見つかりません。ホストを先に起動してください。")