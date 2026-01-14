import mmap
from multiprocessing import shared_memory

class SBBClient:
    def __init__(self, client_id: str, registry_name: str = "/sbb_host_registry"):
        self.client_id = client_id
        self.registry_name = registry_name
        self.own_shm = None
        self.host_reg_shm = None

    def initialize_resource(self, size: int):
        # 1. 自身が利用する共有メモリを作成
        # 名前は client_id を元にユニークなものを生成する
        shm_name = f"/sbb_shm_{self.client_id}"
        self.own_shm = shared_memory.SharedMemory(name=shm_name, create=True, size=size)
        
        # 2. ホストが作成済みの管理用共有メモリにアクセス
        try:
            self.host_reg_shm = shared_memory.SharedMemory(name=self.registry_name)
            self._register_to_host(shm_name)
        except FileNotFoundError:
            # ホストが起動していない場合の例外処理
            self.own_shm.close()
            self.own_shm.unlink()
            raise RuntimeError("Host registration memory not found.")

    def _register_to_host(self, shm_name: str):
        # ホスト側の管理メモリに自身の名前を追記するロジック
        name_bytes = shm_name.encode('utf-8').ljust(64, b'\x00')
        # 管理用メモリをバイト配列として扱い、空き領域を探して書き込む
        current_data = self.host_reg_shm.buf
        # 簡易的な例として、先頭の空いている場所に書き込む
        for i in range(0, len(current_data), 64):
            if current_data[i:i+1] == b'\x00':
                current_data[i:i+64] = name_bytes
                break

    def close(self):
        if self.own_shm:
            self.own_shm.close()
        if self.host_reg_shm:
            self.host_reg_shm.close()