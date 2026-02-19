# ============================
# Page Table Module
# ============================

PAGE_SIZE = 256
OFFSET_MASK = 0xFF

class PageTable:
    def __init__(self, guest_name):
        self.guest_name = guest_name
        self.table = {}

    def map_page(self, vpn, ppn):
        self.table[vpn] = ppn

    def get_ppn(self, vpn):
        if vpn not in self.table:
            return None
        return self.table[vpn]

    def display(self):
        print(f"\nPage Table of {self.guest_name}")
        for vpn, ppn in self.table.items():
            print(f"VPN {vpn} -> PPN {ppn}")
