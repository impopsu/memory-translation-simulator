from page_table import PageTable
from tlb import TLB
from translator import AddressTranslator

# ================================
# Setup Guest A
# ================================
guestA_table = PageTable("Guest A")
guestA_table.map_page(0, 10)
guestA_table.map_page(1, 11)
guestA_table.map_page(2, 12)

guestA_table.display()

# ================================
# Setup Guest B
# ================================
guestB_table = PageTable("Guest B")
guestB_table.map_page(0, 20)
guestB_table.map_page(1, 21)
guestB_table.map_page(2, 22)

guestB_table.display()

# ================================
# Create TLB (shared)
# ================================
tlb = TLB(size=4)

# ================================
# Guest A Access
# ================================
print("\n=== Guest A Access ===")
translatorA = AddressTranslator(guestA_table, tlb)

va = 266
translatorA.translate(va)
translatorA.translate(va)  # should HIT

# ================================
# Context Switch → Flush TLB
# ================================
tlb.flush()

# ================================
# Guest B Access (Isolation Test)
# ================================
print("\n=== Guest B Access (Isolation Test) ===")
translatorB = AddressTranslator(guestB_table, tlb)
translatorB.translate(va)

# ================================
# Page Fault Test
# ================================
print("\n=== Page Fault Test ===")
invalid_va = 0x0500
translatorA.translate(invalid_va)
