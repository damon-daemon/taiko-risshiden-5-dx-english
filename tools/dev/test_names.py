"""Run the names.py hooks of build/out/Taiko5DX.exe in unicorn on sample records.

  test_names.py [EXE]
"""
import os, struct, sys
import pefile, unicorn
from unicorn import x86_const as X

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
import names, setup

EXE = sys.argv[1] if len(sys.argv) > 1 else os.path.join(setup.ROOT, 'build', 'out', 'Taiko5DX.exe')

def load():
    pe = pefile.PE(EXE)
    mu = unicorn.Uc(unicorn.UC_ARCH_X86, unicorn.UC_MODE_64)
    base = pe.OPTIONAL_HEADER.ImageBase
    size = (pe.OPTIONAL_HEADER.SizeOfImage + 0xFFFF) & ~0xFFFF
    mu.mem_map(base, size)
    for s in pe.sections:
        d = s.get_data()
        mu.mem_write(base + s.VirtualAddress, d[:max(s.Misc_VirtualSize, len(d))])
    mu.mem_map(0x10000000, 0x100000)     # stack + scratch
    # the hook block (slot 0 = full-name tail) is where the full-name site jumps to
    at = names.FULL_NAME_TAIL[0]
    jmp = bytes(mu.mem_read(at, 5))
    assert jmp[0] == 0xE9, 'full-name site not patched: %s' % jmp.hex()
    return mu, at + 5 + struct.unpack('<i', jmp[1:])[0], pe

def record(f, g):
    b = lambda s: s.encode('cp932')[:9].ljust(9, b'\0')
    return b(f) + b(g) + b'\0' * 6

def run(mu, start, until, regs):
    mu.reg_write(X.UC_X86_REG_RSP, 0x10080000)
    for r, v in regs.items():
        mu.reg_write(r, v)
    mu.emu_start(start, until, count=100000)

def cstr(mu, a):
    out = b''
    while True:
        c = bytes(mu.mem_read(a, 1))
        if c == b'\0':
            return out.decode('cp932')
        out += c
        a += 1

def main():
    mu, code, pe = load()
    # entry slots: 0 = full-name tail, 1+i = names.SITES[i]
    mu.mem_write(0x10000000, struct.pack('<QQQ', 0, 0x10001000, 0))   # person obj: +8 = record
    buf = 0x10002000
    cases = [('木下', '藤吉郎'), ('羽柴', '秀吉'), ('', 'マリア'), ('弥', '助'), ('ハイレ', 'ディン'),
             ('木下', 'ほげ'), ('ほげ', 'ふが'), ('一柳', '直末')]
    for f, g in cases:
        mu.mem_write(0x10001000, record(f, g))
        mu.mem_write(buf, b'\xAA' * 64)
        run(mu, code, names.FULL_NAME_RET, {X.UC_X86_REG_RAX: buf, X.UC_X86_REG_RDI: 0x10000000})
        full = cstr(mu, mu.reg_read(X.UC_X86_REG_RBX))
        # msg 'e' (slot 1): rbx = person -> rax ; msg 'f' (slot 3): -> rdx
        run(mu, code + 64, names.SITES[0][3], {X.UC_X86_REG_RBX: 0x10000000})
        fam = cstr(mu, mu.reg_read(X.UC_X86_REG_RAX))
        run(mu, code + 64 * 3, names.SITES[2][3], {X.UC_X86_REG_RBX: 0x10000000})
        giv = cstr(mu, mu.reg_read(X.UC_X86_REG_RDX))
        # event given (slot 5): rax = person, rsi kept -> rcx = rsi, rdx = given
        run(mu, code + 64 * 5, names.SITES[4][3], {X.UC_X86_REG_RAX: 0x10000000, X.UC_X86_REG_RSI: 0x1234})
        assert mu.reg_read(X.UC_X86_REG_RCX) == 0x1234
        egiv = cstr(mu, mu.reg_read(X.UC_X86_REG_RDX))
        print('%s %s -> full %r, e %r, f %r, event f %r' % (f, g, full, fam, giv, egiv))
    # null record
    mu.mem_write(0x10000000, struct.pack('<QQQ', 0, 0, 0))
    run(mu, code, names.FULL_NAME_NULL, {X.UC_X86_REG_RAX: buf, X.UC_X86_REG_RDI: 0x10000000})
    print('null record ok, rax == buffer:', mu.reg_read(X.UC_X86_REG_RAX) == buf)
    # house name + suffix ("%s %s"): the castle panel's Allegiance and the shop popup's Clan
    # row, run from the patched call site through its stub. rax = vtable whose [+0x38]
    # returns the name; afterwards rax = the name to format (English if known), r9 = rbx.
    vtbl, getter, name, suffix = 0x10003000, 0x10003100, 0x10003200, 0x10003300
    mu.mem_write(vtbl + 0x38, struct.pack('<Q', getter))
    mu.mem_write(getter, b'\x48\xb8' + struct.pack('<Q', name) + b'\xc3')   # mov rax, name; ret
    mu.mem_write(suffix, b'Direct\0')
    kept = {X.UC_X86_REG_RBX: suffix, X.UC_X86_REG_RBP: 0xB1B1, X.UC_X86_REG_RSI: 0x5151,
            X.UC_X86_REG_RDI: 0xD1D1, X.UC_X86_REG_R12: 0xC0C0, X.UC_X86_REG_R13: 0xC1C1,
            X.UC_X86_REG_R14: 0xE0E0, X.UC_X86_REG_R15: 0xF0F0}
    bad = 0
    for at, _, _, ret in names.SITES[-2:]:
        for jp, want in (('今川', 'Imagawa'), ('島津', 'Shimazu'), ('本願寺', None), ('ほげ', 'ほげ'),
                         ('Imagawa', 'Imagawa')):
            mu.mem_write(name, jp.encode('cp932') + b'\0')
            run(mu, at, ret, {**kept, X.UC_X86_REG_RAX: vtbl, X.UC_X86_REG_RCX: 0x7777})
            got = cstr(mu, mu.reg_read(X.UC_X86_REG_RAX))
            ok = (mu.reg_read(X.UC_X86_REG_R9) == suffix
                  and mu.reg_read(X.UC_X86_REG_RSP) == 0x10080000
                  and all(mu.reg_read(r) == v for r, v in kept.items())
                  and (got == want if want else got.isascii()))
            bad += not ok
            print('%-4s %X %s -> %r' % ('ok' if ok else 'BAD', at, jp, got))
    print('house name sites: %d failed' % bad)
    return bad

if __name__ == '__main__':
    sys.exit(1 if main() else 0)
