# ============================
# TLB Module
# ============================

class TLB:
    def __init__(self, size=4):
        self.size = size
        self.cache = {}  # vpn -> ppn
        self.lru_order = []  # track usage order

    def lookup(self, vpn):
        if vpn in self.cache:
            print(f"[TLB HIT] VPN {vpn} found in TLB")
            # move to most recently used
            self.lru_order.remove(vpn)
            self.lru_order.append(vpn)
            return self.cache[vpn]
        print(f"[TLB MISS] VPN {vpn} not in TLB")
        return None

    def insert(self, vpn, ppn):
        if vpn in self.cache:
            self.lru_order.remove(vpn)
        elif len(self.cache) >= self.size:
            # remove least recently used
            lru_vpn = self.lru_order.pop(0)
            del self.cache[lru_vpn]
            print(f"[TLB REPLACE] Removing VPN {lru_vpn}")

        self.cache[vpn] = ppn
        self.lru_order.append(vpn)
        print(f"[TLB INSERT] VPN {vpn} -> PPN {ppn}")

    def flush(self):
        self.cache.clear()
        self.lru_order.clear()
        print("[TLB FLUSH] Context switch, clearing TLB")
