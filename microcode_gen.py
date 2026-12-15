# Control Bits:

# 20 19 18 17 16 15 14 13 12 11 10 9 8 7 6 5 4 3 2 1 0
# S  M  M  M  M  I  BUS_SOUR P  L  R R P S R M S S S A
# t  A  E  E  D  R           C  I  E B C G F K R U T C
# e  R  M  M  R  L           L  H  T P J N W R A B A C
# p  L  W  R  L                      L M E   D C R W L
# R                                  U P X   7   A E

# ROM Address:
# 9 8 7 6 5 4 3 2 1 0
# Z N OPCODE    STEP

# Naming the bits for easier access
step_reset = 1<<20
mar_load = 1<<19
mem_write = 1<<18
mem_read = 1<<17
mdr_load = 1<<16
ir_load = 1<<15
alu_output = (1<<14) + (1<<12)
imm_output = 1<<14
mdr_output = (1<<13) + (1<<12)
pc_output = 1<<13
regfile_a_output = (1<<14) + (1<<12)
regfile_b_output = 1<<12
pc_load = 1<<11
lih = 1<<10
ret = 1<<9
choose_rb_plus_off = 1<<8
pc_jmp = 1<<7
sign_extend = 1<<6
regfile_write = 1<<5
make_rd_7 = 1<<4
store_ra_changed = 1<<3
sub_ra = 1<<2
status_we = 1<<1
acc_load = 1

# Setting all addresses to safe step reset state, and then modifying valid addresses to the intended controls
l = [step_reset] * 1024

for ubits in range(128):
    l[ubits * 8 + 0] = pc_output | mar_load | mem_read # T0 operation - mem_read is needed here to enable the ram_word for the falling edge so that it can actually fetch the data
    l[ubits * 8 + 1] = pc_load | mdr_load | mem_read   # T1 operation - mem_read is needed to switch mdr input to take from ram_word instead of common bus
    l[ubits * 8 + 2] = mdr_output | ir_load            # T2 operation


# HLT - Infinite Loop of step reset, cuts off the fetching cycle.
for opcode in [1]:
    for zn in range(4):
        l[zn * 256 + opcode * 8 + 0] = step_reset
        l[zn * 256 + opcode * 8 + 1] = step_reset # Not actually needed, only +3 is needed to send it back to 0, and then a reset at 0 infinite loops it.
        l[zn * 256 + opcode * 8 + 2] = step_reset # Not actually needed
        l[zn * 256 + opcode * 8 + 3] = step_reset


# F1 - ADD, SUB, AND, OR, XOR, SLT
for opcode in [9, 10, 13, 14, 15, 19]:
    for zn in range(4):
        l[zn * 256 + opcode * 8 + 3] = regfile_b_output | acc_load
        l[zn * 256 + opcode * 8 + 4] = alu_output | regfile_write | step_reset


# F2 - NOT
for opcode in [16]:
    for zn in range(4):
        l[zn * 256 + opcode * 8 + 3] = alu_output | regfile_write | step_reset


# F2 - MOV
for opcode in [2]:
    for zn in range(4):
        l[zn * 256 + opcode * 8 + 3] = regfile_a_output | regfile_write | step_reset


# F0 - NOP
for opcode in [0]:
    for zn in range(4):
        l[zn * 256 + opcode * 8 + 3] = step_reset


# F3 - LIL
for opcode in [3]:
    for zn in range(4):
        l[zn * 256 + opcode * 8 + 3] = imm_output | regfile_write | step_reset


# F3 - LIH
for opcode in [4]:
    for zn in range(4):
        l[zn * 256 + opcode * 8 + 3] = imm_output | regfile_write | lih | step_reset


# F3 - SHL, SHR
for opcode in [17, 18]:
    for zn in range(4):
        l[zn * 256 + opcode * 8 + 3] = imm_output | acc_load
        l[zn * 256 + opcode * 8 + 4] = alu_output | regfile_write | step_reset


# F3 - ADDI
for opcode in [11]:
    for zn in range(4):
        l[zn * 256 + opcode * 8 + 3] = imm_output | acc_load | sign_extend
        l[zn * 256 + opcode * 8 + 4] = alu_output | regfile_write | step_reset


# F4 - LDW
for opcode in [5]:
    for zn in range(4):
        l[zn * 256 + opcode * 8 + 3] = regfile_b_output | choose_rb_plus_off | mar_load | mem_read
        l[zn * 256 + opcode * 8 + 4] = mdr_load | mem_read 
        l[zn * 256 + opcode * 8 + 5] = mdr_output | regfile_write | step_reset


# F4 - STW
for opcode in [6]:
    for zn in range(4):
        l[zn * 256 + opcode * 8 + 3] = regfile_b_output | choose_rb_plus_off | mar_load
        l[zn * 256 + opcode * 8 + 4] = regfile_a_output | mdr_load
        l[zn * 256 + opcode * 8 + 5] = mem_write | step_reset


# F4 - LDB
for opcode in [7]:
    for zn in range(4):
        l[zn * 256 + opcode * 8 + 3] = regfile_b_output | choose_rb_plus_off | mar_load | mem_read
        l[zn * 256 + opcode * 8 + 4] = mdr_load | mem_read
        l[zn * 256 + opcode * 8 + 5] = mdr_output | acc_load
        l[zn * 256 + opcode * 8 + 6] = alu_output | regfile_write | step_reset


# F4 - STB
for opcode in [8]:
    for zn in range(4):
        l[zn * 256 + opcode * 8 + 3] = regfile_b_output | choose_rb_plus_off | mar_load | mem_read
        l[zn * 256 + opcode * 8 + 4] = mdr_load | mem_read
        l[zn * 256 + opcode * 8 + 5] = mdr_output | acc_load
        l[zn * 256 + opcode * 8 + 6] = alu_output | mdr_load
        l[zn * 256 + opcode * 8 + 7] = mem_write | step_reset


# F5 - BZ
for opcode in [20]:
    for zn in range(4):
        l[zn * 256 + opcode * 8 + 3] = status_we

    # Zero case:
    l[512 + opcode * 8 + 4] = pc_jmp | pc_load | step_reset


# F5 - BN
for opcode in [21]:
    for zn in range(4):
        l[zn * 256 + opcode * 8 + 3] = status_we

    # Negative case:
    l[256 + opcode * 8 + 4] = pc_jmp | pc_load | step_reset


# F6 - JMP
for opcode in [22]:
    for zn in range(4):
        l[zn * 256 + opcode * 8 + 3] = pc_jmp | pc_load | step_reset


# F6 - CALL
for opcode in [23]:
    for zn in range(4):
        l[zn * 256 + opcode * 8 + 3] = pc_output | regfile_write
        l[zn * 256 + opcode * 8 + 4] = pc_jmp | pc_load | step_reset


# F0 - RET
for opcode in [24]:
    for zn in range(4):
        l[zn * 256 + opcode * 8 + 3] = regfile_a_output | ret | pc_load | step_reset


# F7 - PUSH
for opcode in [25]:
    for zn in range(4):
        l[zn * 256 + opcode * 8 + 3] = store_ra_changed | sub_ra | make_rd_7 | regfile_write
        l[zn * 256 + opcode * 8 + 4] = regfile_b_output | mdr_load
        l[zn * 256 + opcode * 8 + 5] = regfile_a_output | mar_load
        l[zn * 256 + opcode * 8 + 6] = mem_write | step_reset


# F7 - POP
for opcode in [26]:
    for zn in range(4):
        l[zn * 256 + opcode * 8 + 3] = regfile_a_output | mar_load | mem_read
        l[zn * 256 + opcode * 8 + 4] = mdr_load | mem_read
        l[zn * 256 + opcode * 8 + 5] = mdr_output | regfile_write
        l[zn * 256 + opcode * 8 + 6] = store_ra_changed | make_rd_7 | regfile_write | step_reset
        

# Printing the ROM into the .hex file
with open("control_rom.hex", "w") as f:
    f.write("v2.0 raw\n")
    for word in l:
        f.write(f"{hex(word)[2:]}\n")



# ---------------- consistency checks + log ----------------

defined = [o for o in range(27) if o != 12]          # opcode 12 (MUL) and 27-31 are undefined
A = lambda zn, op, t: zn * 256 + op * 8 + t          # ROM address
has = lambda w, s: (w & s) == s
src = lambda w: (w >> 12) & 7 != 0                   # a bus source is selected
nm = lambda a: f"opcode {(a >> 3) & 31} T{a & 7} zn={a >> 8}"
log = []

def check(name, bad):
    log.append(("PASS  " if not bad else "FAIL  ") + name + "".join("\n        " + b for b in bad[:5]))

# 1. BUS_SOURCE is one 3-bit field, so a word can name only one source; 110 and 111 are unassigned
check("1. no control word selects more than one bus source",
      [nm(a) for a, w in enumerate(l) if (w >> 12) & 7 in (6, 7)])

# 2. the last non-default word of each instruction asserts STEP_RESET; HLT holds the counter at T0
#    (BZ/BN are skipped: their not-taken T4 word is the default STEP_RESET by design, check 5 covers the taken word)
bad = []
for op in defined:
    for zn in range(4):
        used = [w for w in (l[A(zn, op, t)] for t in range(3, 8)) if w != step_reset]
        if op == 1 and l[A(zn, op, 0)] != step_reset: bad.append("HLT T0 is not STEP_RESET")
        if op not in (1, 20, 21) and used and not used[-1] & step_reset: bad.append(f"opcode {op} zn={zn} relies on the default word")
check("2. every implemented instruction asserts STEP_RESET (HLT holds at T0)", bad)

# 3. no MEM_READ with MEM_WRITE
check("3. MEM_READ and MEM_WRITE never asserted together",
      [nm(a) for a, w in enumerate(l) if has(w, mem_read) and has(w, mem_write)])

# 4. a write enable needs a bus source, or its own internal source (second item in each pair)
rules = [(mar_load, 0), (ir_load, 0), (acc_load, 0), (mdr_load, mem_read),
         (regfile_write, store_ra_changed), (pc_load, pc_jmp | ret | mem_read)]
bad = [f"{nm(a)}: no source for write enable {hex(s)}" for a, w in enumerate(l) for s, ok in rules
       if has(w, s) and not src(w) and not w & ok]
bad += [f"{nm(a)}: MEM_WRITE without an earlier MDR load" for a, w in enumerate(l)
        if has(w, mem_write) and not any(has(l[a - k], mdr_load) for k in range(1, (a & 7) + 1))]
check("4. write enables never asserted without valid source data", bad)

# 5. BZ (relevant flag Z = zn bit 2) and BN (N = zn bit 1): the other flag must not matter, and
#    taken / not taken may differ only in PC_LOAD and PC_JMP. zn = 3 (Z=1 and N=1 together) cannot be
#    produced by the ALU and is left at the default STEP_RESET, so it is excluded from the comparison.
bad = []
for op, rel in ((20, 2), (21, 1)):
    for zn in range(3):
        for t in range(8):
            w, p1, p2 = l[A(zn, op, t)], zn ^ (3 - rel), zn ^ rel
            if (p1 != 3 and w != l[A(p1, op, t)]) or (p2 != 3 and (w ^ l[A(p2, op, t)]) & ~(pc_load | pc_jmp)):
                bad.append(f"opcode {op} T{t} zn={zn}")
    if not has(l[A(rel, op, 4)], pc_load | pc_jmp | step_reset): bad.append(f"opcode {op}: no taken word")
check("5. conditional-branch words differ only in the relevant condition (Z=1,N=1 excluded)", bad)

# 6. undefined opcodes: everything after the fetch (T3 to T7) is a plain STEP_RESET
check("6. no undefined opcode can modify architectural state",
      [nm(A(zn, op, t)) for op in range(32) if op not in defined for zn in range(4)
       for t in range(3, 8) if l[A(zn, op, t)] != step_reset])

log.append("\n" + ("ALL CHECKS PASSED" if all(x.startswith("PASS") for x in log) else "SOME CHECKS FAILED"))
print("\n".join(log))
open("microcode_gen.log", "w").write("\n".join(log) + "\n")
