import ctypes as C
from pathlib import Path
import numpy as np


class Complex(C.Structure):
    _fields_ = [('real', C.c_double), ('imag', C.c_double)]


class Vector(C.Structure):
    _fields_ = [('name', C.c_char_p), ('type', C.c_int), ('flags', C.c_short),
                ('real', C.POINTER(C.c_double)), ('complex', C.POINTER(Complex)),
                ('length', C.c_int)]


class Spice:
    def __init__(self):
        self.messages = []
        self.lib = C.CDLL('libngspice.so.0')
        out = C.CFUNCTYPE(C.c_int, C.c_char_p, C.c_int, C.c_void_p)
        status = C.CFUNCTYPE(C.c_int, C.c_char_p, C.c_int, C.c_void_p)
        ex = C.CFUNCTYPE(C.c_int, C.c_int, C.c_bool, C.c_bool, C.c_int, C.c_void_p)
        def output(s, *args):
            self.messages.append(s.decode(errors='replace'))
            return 0
        self.callbacks = [out(output), status(lambda *a: 0), ex(lambda *a: 0)]
        self.lib.ngSpice_Init(*self.callbacks, None, None, None, None)
        self.lib.ngSpice_Command.argtypes = [C.c_char_p]
        self.lib.ngGet_Vec_Info.argtypes = [C.c_char_p]
        self.lib.ngGet_Vec_Info.restype = C.POINTER(Vector)

    def cmd(self, command):
        return self.lib.ngSpice_Command(command.encode())

    def source(self, path):
        self.cmd('destroy all')
        self.cmd('source ' + str(Path(path).resolve()))

    def vector(self, name):
        p = self.lib.ngGet_Vec_Info(name.encode())
        if not p:
            raise KeyError(name + '\n' + '\n'.join(self.messages[-20:]))
        v = p.contents
        if v.real:
            return np.ctypeslib.as_array(v.real, (v.length,)).copy()
        a = np.ctypeslib.as_array(C.cast(v.complex, C.POINTER(C.c_double)), (2*v.length,)).copy()
        return a[::2] + 1j*a[1::2]


MODEL = '.model LABNPN NPN(IS=1e-15 BF=100 BR=1 VAF=100 VAR=20 RB=10 RC=1 RE=0.1 CJE=20p VJE=0.75 MJE=0.33 CJC=4p VJC=0.75 MJC=0.33 TF=0.35n TR=50n)'


if __name__ == '__main__':
    s = Spice()
    for fb in (0, 1):
        text = f'''Lab5 original two-stage, FB={fb}
VCC vcc 0 8
VIN vin 0 AC 1
C2 vin b1 10u
R5 vcc b1 100k
Q1 c1 b1 e1 LABNPN
R3 vcc c1 3.3k
R4 e1 0 2k
C1 c1 b2 10u
R1 vcc b2 470k
Q2 out b2 0 LABNPN
R2 vcc out 4.7k
''' + ('R6 out e1 18k\n' if fb else '') + MODEL + '\n.end\n'
        path = Path(f'work/probe{fb}.cir'); path.write_text(text)
        s.source(path); s.cmd('op')
        print('FB',fb)
        for n in ['b1','e1','c1','b2','out','@q1[ic]','@q1[ib]','@q2[ic]','@q2[ib]','@q1[gm]','@q1[gpi]','@q1[gmu]']:
            try: print(n,s.vector(n))
            except KeyError as e: print(e)
        s.cmd('ac dec 150 0.1 1G')
        f=s.vector('frequency').real; a=s.vector('out'); j=np.argmin(abs(f-1e3));print('GAIN1k',a[j],abs(a[j]),np.angle(a[j],deg=True))
