"""Run the number printers of the patched Taiko5DX.exe in unicorn (uihooks MAN): amounts of
10,000 or more come out as digits with commas instead of the Japanese 万 / 億 units.

  test_man.py [EXE]   (default: build/Taiko5DX_patched.exe)

Each case runs in EXE and in a copy of it with the two hook sites (uihooks.MAN_T, MAN_K) put
back to the game's bytes, which shows what the patch printed before.
%t / %T: 0x1406EDCC0 (emit callback, value, width, full-width flag). Below 10,000 the output,
return value and registers must equal the copy's; from 10,000 up the output must be the
plain number with commas, padded to the width, and the return value as before (sign + width).
%k / %K: the buffer printf 0x140692080 (buffer, size, format, arguments) on a value counted
in 10,000s. Each run checks that rsp comes back balanced and that rbx, rbp, rsi, rdi and
r12-r15 are preserved. The language checks return 0 (Japanese), the profiler call and the
stack-cookie check return at once, and sprintf (0x140024FF5) is done here for "%d" and
plain text.
"""
import os, struct, sys
import pefile, unicorn
from unicorn import x86_const as X

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
import setup, uihooks

EXE = sys.argv[1] if len(sys.argv) > 1 else os.path.join(setup.ROOT, 'build', 'Taiko5DX_patched.exe')
T_PRINT, K_PRINTF = 0x1406EDCC0, 0x140692080
RET0 = [0x140022EE4, 0x14002BF6C, 0x140004C32]   # profiler, language x2: return 0
COOKIE = 0x140028D21                              # stack-cookie check: returns, rax kept
SPRINTF = 0x140024FF5
SCRATCH, EMIT, RET, BUF, FMT, ARGS, TOP = (0x10000000, 0x10050000, 0x10060000, 0x10070000,
                                          0x10071000, 0x10072000, 0x10080000)
SAVED = {X.UC_X86_REG_RBX: 0xB0B0, X.UC_X86_REG_RBP: 0xB1B1, X.UC_X86_REG_RSI: 0x5151,
         X.UC_X86_REG_RDI: 0xD1D1, X.UC_X86_REG_R12: 0xC0C0, X.UC_X86_REG_R13: 0xC1C1,
         X.UC_X86_REG_R14: 0xE0E0, X.UC_X86_REG_R15: 0xF0F0}

MISALIGNED = []

def cstr(mu, a):
    out = b''
    while (c := bytes(mu.mem_read(a, 1))) != b'\0':
        out += c
        a += 1
    return out

def load(path, unhook=False):
    pe = pefile.PE(path)
    mu = unicorn.Uc(unicorn.UC_ARCH_X86, unicorn.UC_MODE_64)
    base = pe.OPTIONAL_HEADER.ImageBase
    mu.mem_map(base, (pe.OPTIONAL_HEADER.SizeOfImage + 0xFFFF) & ~0xFFFF)
    for s in pe.sections:
        d = s.get_data()
        mu.mem_write(base + s.VirtualAddress, d[:max(s.Misc_VirtualSize, len(d))])
    if unhook:
        for at, old in (uihooks.MAN_T, uihooks.MAN_K):
            mu.mem_write(at, bytes.fromhex(old))
    mu.mem_map(SCRATCH, 0x100000)
    mu.mem_write(EMIT, b'\xc3')
    mu.mem_write(RET, b'\xf4')
    out = []

    def ret(uc, rax):
        sp = uc.reg_read(X.UC_X86_REG_RSP)
        uc.reg_write(X.UC_X86_REG_RIP, struct.unpack('<Q', bytes(uc.mem_read(sp, 8)))[0])
        uc.reg_write(X.UC_X86_REG_RSP, sp + 8)
        if rax is not None:
            uc.reg_write(X.UC_X86_REG_RAX, rax)

    def on_emit(uc, a, n, _):
        out.append(uc.reg_read(X.UC_X86_REG_RCX) & 0xFF)
        if uc.reg_read(X.UC_X86_REG_RSP) % 16 != 8:          # the call came from an aligned rsp
            MISALIGNED.append(a)
    for a in RET0:
        mu.hook_add(unicorn.UC_HOOK_CODE, lambda uc, a_, n, _: ret(uc, 0), begin=a, end=a)

    def on_sprintf(uc, a, n, _):
        dst, fmt = uc.reg_read(X.UC_X86_REG_RCX), cstr(uc, uc.reg_read(X.UC_X86_REG_RDX))
        if fmt == b'%d':
            v = uc.reg_read(X.UC_X86_REG_R8) & 0xFFFFFFFF
            s = b'%d' % (v - (1 << 32) if v >> 31 else v)
        elif fmt == b'%4d':
            s = b'%4d' % (uc.reg_read(X.UC_X86_REG_R8) & 0xFFFFFFFF)
        elif b'%' not in fmt:
            s = fmt
        else:
            raise SystemExit('sprintf %r' % fmt)
        uc.mem_write(dst, s + b'\0')
        ret(uc, len(s))
    mu.hook_add(unicorn.UC_HOOK_CODE, lambda uc, a_, n, _: ret(uc, None), begin=COOKIE, end=COOKIE)
    mu.hook_add(unicorn.UC_HOOK_CODE, on_emit, begin=EMIT, end=EMIT)
    mu.hook_add(unicorn.UC_HOOK_CODE, on_sprintf, begin=SPRINTF, end=SPRINTF)
    return mu, out

def call(mu, fn, args):
    rsp = TOP - 0x100 - 8
    mu.mem_write(rsp, struct.pack('<Q', RET))
    mu.reg_write(X.UC_X86_REG_RSP, rsp)
    for r, v in SAVED.items():
        mu.reg_write(r, v)
    for r, v in zip((X.UC_X86_REG_RCX, X.UC_X86_REG_RDX, X.UC_X86_REG_R8, X.UC_X86_REG_R9), args):
        mu.reg_write(r, v & 0xFFFFFFFFFFFFFFFF)
    mu.emu_start(fn, RET, count=200000)
    ok = (mu.reg_read(X.UC_X86_REG_RSP) == rsp + 8
          and all(mu.reg_read(r) == v for r, v in SAVED.items()))
    return mu.reg_read(X.UC_X86_REG_RAX) & 0xFFFFFFFF, ok

def commas(v):
    return ('-' if v < 0 else '') + format(abs(v), ',')

T_CASES = [(0, 0, 0), (36, 0, 0), (9999, 0, 0), (9999, 6, 0), (-5, 0, 0), (-9999, 0, 0),
           (5, 0, 1), (120, 0, 1), (9999, 0, 1), (-7, 0, 1), (12, 4, 1),
           (10000, 0, 0), (360000, 0, 0), (365432, 0, 0), (1234567, 0, 0), (99999999, 0, 0),
           (123456789, 0, 0), (-360000, 0, 0), (360000, 10, 0), (360000, 3, 0),
           (10 ** 15, 0, 0), (360000, 0, 1), (2 ** 31 + 7, 0, 0)]
K_CASES = [(b'%k', 0), (b'%k', 1), (b'%k', 36), (b'%k', 9999), (b'%k', 10000), (b'%k', 12345),
           (b'%k', 214748), (b'%k', -36), (b'%K', 36), (b'%K', 10005), (b'Funds %k kan.', 36)]

def main():
    new, got_new = load(EXE)
    old, got_old = load(EXE, unhook=True)
    bad = 0
    for v, width, wide in T_CASES:
        res = []
        for mu, got in ((new, got_new), (old, got_old)):
            del got[:]
            r, ok = call(mu, T_PRINT, (EMIT, v, width, wide))
            res.append((bytes(got), r, ok))
        (t, r, ok), (t0, r0, _) = res
        if abs(v) < 10000:
            want, want_r = t0, r0
        else:
            sign = b' -' if v < 0 else b''                # non-wide sign, written before the hook
            want = sign + b' ' * max(0, width - len(commas(abs(v)))) + commas(abs(v)).encode()
            want_r = (2 if v < 0 else 0) + width       # sign + (width - length) + length, as before
        good = ok and t == want and r == want_r
        bad += not good
        print('%-4s %%%s %d width %d: %r (was %r)' % ('ok' if good else 'BAD', 'T' if wide else 't',
              v, width, t.decode('cp932'), t0.decode('cp932', 'replace')))
    for fmt, v in K_CASES:
        res = []
        for mu in (new, old):
            mu.mem_write(BUF, b'\xee' * 64)
            mu.mem_write(FMT, fmt + b'\0')
            mu.mem_write(ARGS, struct.pack('<q', v))
            r, ok = call(mu, K_PRINTF, (BUF, 64, FMT, ARGS))
            res.append((cstr(mu, BUF), ok))
        (t, ok), (t0, _) = res
        want = fmt.replace(b'%k', b'%s').replace(b'%K', b'%s') % commas(v * 10000).encode()
        good = ok and t == want
        bad += not good
        print('%-4s %s %d: %r (was %r)' % ('ok' if good else 'BAD', fmt.decode(), v, t.decode(),
                                          t0.decode('cp932', 'replace')))
    bad += bool(MISALIGNED)
    print('emit calls with rsp out of alignment:', len(MISALIGNED))
    print('%d of %d failed' % (bad, len(T_CASES) + len(K_CASES)))
    return bad

if __name__ == '__main__':
    sys.exit(1 if main() else 0)
