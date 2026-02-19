from page_table import OFFSET_MASK

class AddressTranslator:
    def __init__(self, page_table, tlb):
        self.page_table = page_table
        self.tlb = tlb

    def translate(self, virtual_address):
        print("\n==============================")
        print(f"[TRANSLATE REQUEST] VA = {virtual_address}")

        # Extract VPN and Offset
        vpn = virtual_address >> 8
        offset = virtual_address & OFFSET_MASK

        print(f"[STEP 1] Extract VPN and Offset")
        print(f"        VPN    = {vpn}")
        print(f"        OFFSET = {offset}")

        # Check TLB
        print(f"[STEP 2] Check TLB for VPN {vpn}")
        ppn = self.tlb.lookup(vpn)

        # If TLB Miss → Check Page Table
        if ppn is None:
            print(f"[STEP 3] TLB MISS → Check Page Table")

            ppn = self.page_table.get_ppn(vpn)

            if ppn is None:
                print(f"[PAGE FAULT] VPN {vpn} not found in Page Table")
                print("==============================")
                return None

            print(f"[STEP 4] Found in Page Table: PPN = {ppn}")
            print(f"[STEP 5] Insert into TLB")
            self.tlb.insert(vpn, ppn)
        else:
            print(f"[STEP 3] TLB HIT → PPN = {ppn}")

        # Combine to Physical Address
        physical_address = (ppn << 8) | offset

        print(f"[STEP 6] Combine PPN and OFFSET")
        print(f"        Physical Address = {physical_address}")
        print("==============================")

        return physical_address
