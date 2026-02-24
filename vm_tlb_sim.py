"""
Virtual Memory & TLB Engine Simulator
For Virtual Machine Memory Isolation Project
"""

class PageFault(Exception):
    pass

class PageTable:
    def __init__(self, guest_name):
        self.guest_name = guest_name
        self.table = {}  # vpn -> ppn

    def map_page(self, vpn, ppn):
        self.table[vpn] = ppn

    def get_ppn(self, vpn):
        return self.table.get(vpn, None)

    def display(self):
        print(f"Page Table for {self.guest_name}:")
        for vpn, ppn in self.table.items():
            print(f"  VPN {vpn} -> PPN {ppn}")

class TLB:

    def __init__(self, size=4, debug_mode=False):
        self.size = size
        self.cache = {}  # (guest_name, vpn) -> ppn
        self.order = []  # FIFO order of (guest_name, vpn)
        self.debug_mode = debug_mode

    def lookup(self, guest_name, vpn):
        key = (guest_name, vpn)
        if key in self.cache:
            if self.debug_mode:
                print(f"[TLB HIT] {guest_name} VPN {vpn} found in TLB")
            else:
                print(f"TLB HIT")
            return self.cache[key]
        if self.debug_mode:
            print(f"[TLB MISS] {guest_name} VPN {vpn} not in TLB")
        else:
            print(f"TLB MISS")
        return None

    def insert(self, guest_name, vpn, ppn):
        key = (guest_name, vpn)
        if key in self.cache:
            # Already present, update order
            self.order.remove(key)
        elif len(self.cache) >= self.size:
            # FIFO: remove oldest
            old_key = self.order.pop(0)
            del self.cache[old_key]
            if self.debug_mode:
                print(f"[TLB REPLACE] Removing {old_key[0]} VPN {old_key[1]}")
        self.cache[key] = ppn
        self.order.append(key)
        if self.debug_mode:
            print(f"[TLB INSERT] {guest_name} VPN {vpn} -> PPN {ppn}")

    def flush(self):
        self.cache.clear()
        self.order.clear()
        if self.debug_mode:
            print("[TLB FLUSH] Context switch, clearing TLB")

class MemoryManager:
    PAGE_SIZE = 256
    OFFSET_MASK = 0xFF

    def __init__(self, guest_name, page_table, tlb, debug_mode=False):
        self.guest_name = guest_name
        self.page_table = page_table
        self.tlb = tlb
        self.debug_mode = debug_mode

    def translate(self, virtual_address):
        vpn = (virtual_address >> 8) & 0xFF
        offset = virtual_address & self.OFFSET_MASK
        if self.debug_mode:
            print("\n==============================")
            print(f"[TRANSLATE REQUEST] Guest: {self.guest_name} | VA = {virtual_address}")
            print(f"[STEP 1] Extract VPN and Offset")
            print(f"        VPN    = {vpn}")
            print(f"        OFFSET = {offset}")
            print(f"[STEP 2] Check TLB for {self.guest_name} VPN {vpn}")
        else:
            print(f"\nGuest: {self.guest_name}")
            print(f"Virtual Address: {virtual_address}")
            print(f"VPN: {vpn}  Offset: {offset}")

        ppn = self.tlb.lookup(self.guest_name, vpn)

        # If TLB Miss → Check Page Table
        if ppn is None:
            if self.debug_mode:
                print(f"[STEP 3] TLB MISS → Check Page Table")
            ppn = self.page_table.get_ppn(vpn)
            if ppn is None:
                if self.debug_mode:
                    print(f"[PAGE FAULT] VPN {vpn} not found in Page Table")
                    print("PAGE FAULT: Loading from disk...")
                    print("==============================")
                else:
                    print("Page Fault: VPN not mapped. Loading from disk...")
                raise PageFault(f"Guest {self.guest_name}: VPN {vpn} not mapped (PAGE FAULT)")
            if self.debug_mode:
                print(f"[STEP 4] Found in Page Table: PPN = {ppn}")
                print(f"[STEP 5] Insert into TLB")
            self.tlb.insert(self.guest_name, vpn, ppn)
        else:
            if self.debug_mode:
                print(f"[STEP 3] TLB HIT → PPN = {ppn}")

        # Combine to Physical Address
        physical_address = (ppn << 8) | offset
        if self.debug_mode:
            print(f"[STEP 6] Combine PPN and OFFSET")
            print(f"        Physical Address = {physical_address}")
            print("==============================")
        else:
            print(f"Physical Address: {physical_address}")
        return physical_address

def isolation_proof(guestA_table, guestB_table):
    # Check for shared PPNs
    a_ppns = set(guestA_table.table.values())
    b_ppns = set(guestB_table.table.values())
    shared = a_ppns & b_ppns
    if shared:
        print(f"[ISOLATION FAIL] Shared physical pages: {shared}")
    else:
        print("[ISOLATION PROOF] Guest A and Guest B do NOT share physical pages.")

def main():

    # Setup Page Tables
    guestA_table = PageTable("Guest A")
    guestB_table = PageTable("Guest B")
    # Map VPNs to unique PPNs for each guest
    guestA_table.map_page(0, 10)
    guestA_table.map_page(1, 11)
    guestA_table.map_page(2, 12)
    guestB_table.map_page(0, 20)
    guestB_table.map_page(1, 21)
    guestB_table.map_page(2, 22)

    print("\n=== PAGE TABLES ===")
    guestA_table.display()
    guestB_table.display()

    isolation_proof(guestA_table, guestB_table)

    # Default: Presentation Mode (debug_mode=False)
    debug_mode = False
    # Shared TLB
    tlb = TLB(size=4, debug_mode=debug_mode)

    # Memory Managers
    mmA = MemoryManager("Guest A", guestA_table, tlb, debug_mode=debug_mode)
    mmB = MemoryManager("Guest B", guestB_table, tlb, debug_mode=debug_mode)

    # Start interactive mode
    interactive_mode(mmA, mmB, tlb)

def interactive_mode(mmA, mmB, tlb):
    """
    Interactive menu for user input and memory access simulation.
    """
    # Allow user to switch mode at start
    first = True
    while True:
        if first:
            print("\n==============================")
            print("Virtual Memory & TLB Engine Simulator - Interactive Mode")
            print("==============================")
            print("Select output mode:")
            print("1. Presentation Mode (default)")
            print("2. Debug Mode (detailed)")
            mode_choice = input("Choose mode (1 or 2): ").strip()
            if mode_choice == '2':
                mmA.debug_mode = True
                mmB.debug_mode = True
                tlb.debug_mode = True
                print("Debug Mode enabled.")
            else:
                mmA.debug_mode = False
                mmB.debug_mode = False
                tlb.debug_mode = False
                print("Presentation Mode enabled.")
            first = False
        print("\n==============================")
        print("Virtual Memory & TLB Engine Simulator - Interactive Mode")
        print("==============================")
        print("1. Access Guest A")
        print("2. Access Guest B")
        print("3. Show Page Tables")
        print("4. Show TLB")
        print("5. Exit")
        choice = input("Select an option (1-5): ").strip()
        if choice == '1' or choice == '2':
            guest = mmA if choice == '1' else mmB
            guest_name = guest.guest_name
            while True:
                va_input = input(f"Enter Virtual Address for {guest_name} (0-65535): ").strip()
                try:
                    va = int(va_input)
                    if 0 <= va <= 65535:
                        break
                    else:
                        print("[ERROR] Address must be between 0 and 65535.")
                except ValueError:
                    print("[ERROR] Invalid input. Please enter a number.")
            try:
                pa = guest.translate(va)
                # Output summary (already printed by translate in both modes)
            except PageFault as e:
                print(f"\nPage Fault: {e}")
        elif choice == '3':
            print("\n--- Page Tables ---")
            mmA.page_table.display()
            mmB.page_table.display()
        elif choice == '4':
            print("\n--- TLB State ---")
            if tlb.cache:
                print("(Guest, VPN) -> PPN (FIFO order):")
                for key in tlb.order:
                    gname, vpn = key
                    print(f"  ({gname}, VPN {vpn}) -> PPN {tlb.cache[key]}")
            else:
                print("TLB is empty.")
        elif choice == '5':
            print("Exiting simulator. Goodbye!")
            break
        else:
            print("[ERROR] Invalid menu option. Please select 1-5.")

if __name__ == "__main__":
    main()