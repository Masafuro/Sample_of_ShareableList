from multiprocessing import shared_memory
import time

class SBBHost:
    def __init__(self, host_name, size=4096):
        self.host_name = host_name
        self.size = size
        self.registry_shm = None
        self.managed_topics = set()
        
        try:
            # 指定されたhostNameで受付窓口を作成
            self.registry_shm = shared_memory.SharedMemory(
                name=self.host_name, create=True, size=self.size
            )
            # 領域をヌル文字で初期化
            self.registry_shm.buf[:self.size] = b'\x00' * self.size
        except FileExistsError:
            # 過去の残骸がある場合は再利用（または例外処理）
            self.registry_shm = shared_memory.SharedMemory(name=self.host_name, create=False)

    def scan_registry(self):
        # 共有メモリから現在の登録文字列を読み出し
        raw_content = bytes(self.registry_shm.buf).rstrip(b'\x00').decode('utf-8')
        if not raw_content:
            return []
        
        # カンマ区切りでトピック名を抽出
        found_topics = [t for t in raw_content.split(',') if t]
        new_arrivals = []
        
        for topic in found_topics:
            if topic not in self.managed_topics:
                self.managed_topics.add(topic)
                new_arrivals.append(topic)
        
        return new_arrivals

    def terminate(self):
        # 管理下にある全トピックのメモリを強制解放
        for topic in self.managed_topics:
            try:
                target_shm = shared_memory.SharedMemory(name=topic, create=False)
                target_shm.close()
                target_shm.unlink()
            except FileNotFoundError:
                pass
        
        # 最後にホスト自身の受付窓口を閉鎖
        if self.registry_shm:
            self.registry_shm.close()
            self.registry_shm.unlink()