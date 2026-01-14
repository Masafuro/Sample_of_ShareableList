from multiprocessing import shared_memory
from multiprocessing import shared_memory
from multiprocessing import resource_tracker

class SharedMemoryOwner:
    def __init__(self):
        # 確立した領域を管理するためのリスト（辞書）
        self.registry = {}

    def create_region(self, name, size):
        # すでに同じ名前で管理していないか確認
        if name in self.registry:
            print(f"Owner: 名前 '{name}' は既に管理下にあります。")
            return
        
        # 領域を確立し、リストに追加
        shm = shared_memory.SharedMemory(name=name, create=True, size=size)
        self.registry[name] = shm
        print(f"Owner: 領域 '{name}' をリストに追加しました。現在の管理数: {len(self.registry)}")

    def destroy_region(self, name):
        # 特定の領域のみを狙って削除
        if name in self.registry:
            shm = self.registry.pop(name)
            shm.close()
            shm.unlink()
            print(f"Owner: 領域 '{name}' を削除しました。")

    def shutdown_all(self):
        # リストにあるすべての領域を安全に破棄
        names = list(self.registry.keys())
        for name in names:
            self.destroy_region(name)
        print("Owner: すべての共有メモリを正常にクリーンアップしました。")



class SharedMemoryUser:
    def __init__(self, name):
        self.name = name
        try:
            self.shm = shared_memory.SharedMemory(name=self.name, create=False)
            resource_tracker.unregister(self.shm._name, "shared_memory")
            print(f"'{self.name}' へのアクセス権を取得しました。")
        except FileNotFoundError:
            print(f"'{self.name}' が見つかりません。")
            raise

    def write(self, data, offset=0):
        # 文字列が渡された場合はバイト列に変換する
        if isinstance(data, str):
            data = data.encode('utf-8')
        
        if offset + len(data) > self.shm.size:
            raise ValueError(f"書き込みサイズが領域 ({self.shm.size} bytes) を超えています。")
        
        # バイト列をバッファに書き込む
        self.shm.buf[offset:offset+len(data)] = data

    def read(self, offset=0):
        # 領域全体を読み取り、バイト列を文字列に戻す
        # 読み取ったバイト列から末尾の空白（ヌルバイト）を除去してデコード
        raw_data = bytes(self.shm.buf[offset:])
        return raw_data.rstrip(b'\x00').decode('utf-8')

    def leave(self):
        self.shm.close()
        print(f"leave from '{self.name}'")