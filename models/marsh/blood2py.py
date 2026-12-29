"""Reads the marsh .inc models (Blood) and runs them in Python, so a change to a model costs a second and not a compile.
Only the small part of the language those files use. The pieces are cut by kit.py and cast, lit and traced by the bloodshot
sheet film (models/city/ttscity.blood)."""
import re
TOK = re.compile(r'\s*(?:(?P<nl>\n)|(?P<c>//[^\n]*)|(?P<n>\d+\.\d+(?:f32|f64)?|\d+(?:u64|u32|f32|i32)?)|(?P<i>[A-Za-z_]\w*)|(?P<s>"[^"]*")|(?P<p>->|\.\.|&&|\|\||==|!=|<=|>=|\+=|-=|\*=|[-+*/%<>=!(){}\[\],.;:|&?]))')
def lex(t):
    o = []; i = 0; t = re.sub(r'[ \t\r]+', ' ', t)
    while i < len(t):
        if t[i] == '\n': o.append(('nl', '\n')); i += 1; continue
        if t[i] == ' ': i += 1; continue
        m = TOK.match(t, i)
        if not m: raise SyntaxError(t[i:i + 60])
        k = m.lastgroup; i = m.end()
        if k == 'c': continue
        o.append((k, m.group(k)))
    return o + [('eof', '')]
class P:
    def __init__(s, t): s.t = lex(t); s.i = 0; s.d = 0; s.out = []
    def pk(s): 
        if s.d: 
            while s.t[s.i][0] == 'nl': s.i += 1
        return s.t[s.i]
    def nx(s): t = s.pk(); s.i += 1; return t
    def is_(s, v): return s.pk()[1] == v and s.pk()[0] != 's'
    def eat(s, v):
        if s.is_(v): s.i += 1; return True
        return False
    def need(s, v):
        t = s.nx()
        if t[1] != v: raise SyntaxError(f"wanted {v} got {t} near {' '.join(x[1] for x in s.t[max(0, s.i - 25):s.i + 5])}")
    def skipnl(s):
        while s.t[s.i][0] == 'nl' or s.t[s.i][1] == ';': s.i += 1
    def typ(s):  # skip a type
        d = 0
        while True:
            t = s.pk()
            if d == 0 and (t[1] in ('=', ',', ')', '{', '|') or t[0] == 'nl'): return
            if t[1] in '[(<': d += 1
            if t[1] in '])>': d -= 1
            s.i += 1
    def top(s):
        while True:
            s.skipnl(); t = s.pk()
            if t[0] == 'eof': return '\n'.join(s.out)
            if t[1] in ('priv', 'pub'): s.i += 1; continue
            if t[1] == 'const': s.i += 1; n = s.nx()[1]; s.need(':'); s.typ(); s.need('='); s.out.append(f"{n} = {s.ex()}"); continue
            if t[1] == 'fn': s.fn(); continue
            raise SyntaxError(str(t))
    def fn(s):
        s.i += 1; n = s.nx()[1]; own = None
        if s.eat('.'): own, n = n, s.nx()[1]
        s.need('('); a = []; s.d += 1
        while not s.is_(')'):
            s.eat('mut'); a.append(s.nx()[1]); s.need(':'); s.typ(); s.eat(',')
        s.d -= 1; s.need(')'); ret = False
        if s.eat('->'): ret = True; s.typ()
        s.out.append(f"def {n}({', '.join(a)}):"); s.block(1, ret)
        if own: s.out.append(f"setattr({own}, '{n}', {n})")
    def block(s, ind, ret=False):
        s.need('{'); d, s.d = s.d, 0; n0 = len(s.out); last = None
        while True:
            s.skipnl()
            if s.eat('}'): break
            last = s.st(ind, ret)
        s.d = d
        if ret and last is not None: s.out[last] = '    ' * ind + 'return ' + s.out[last].strip()
        if len(s.out) == n0: s.out.append('    ' * ind + 'pass')
    def st(s, ind, ret):
        I = '    ' * ind; t = s.pk()[1]; o = s.out
        if t == 'let':
            s.i += 1; n = s.nx()[1]
            if s.eat(':'): s.typ()
            s.need('='); o.append(f"{I}{n} = {s.ex()}"); return
        if t == 'for':
            s.i += 1; n = s.nx()[1]; s.need('in'); a = s.ex()
            if s.eat('..'): b = s.ex(); o.append(f"{I}for {n} in range(int({a}), int({b})):")
            else: o.append(f"{I}for {n} in {a}:")
            s.block(ind + 1); return
        if t == 'while': s.i += 1; o.append(f"{I}while {s.ex()}:"); s.block(ind + 1); return
        if t == 'if':
            s.i += 1; o.append(f"{I}if {s.ex()}:"); s.block(ind + 1, ret and s.tail())
            while s.is_('else'):
                s.i += 1
                if s.eat('if'): o.append(f"{I}elif {s.ex()}:")
                else: o.append(f"{I}else:")
                s.block(ind + 1)
            return
        if t == 'return': s.i += 1; e = '' if s.pk()[0] == 'nl' or s.is_('}') or s.is_(';') else s.ex(); o.append(f"{I}return {e}"); return
        if t == 'continue': s.i += 1; o.append(I + 'continue'); return
        e = s.ex()
        for q in ('=', '+=', '-=', '*='):
            if s.eat(q): o.append(f"{I}{e} {q} {s.ex()}"); return
        o.append(I + e); return len(o) - 1
    def tail(s): return False
    def ex(s): return s.bi(0)
    LV = [('||',), ('&&',), ('==', '!=', '<', '>', '<=', '>='), ('+', '-'), ('*', '/', '%')]
    def bi(s, l):
        if l == len(s.LV): return s.un()
        a = s.bi(l + 1)
        while s.pk()[0] == 'p' and s.pk()[1] in s.LV[l]:
            o = s.nx()[1]; o = {'||': 'or', '&&': 'and'}.get(o, o); a = f"({a} {o} {s.bi(l + 1)})"
        return a
    def un(s):
        if s.eat('-'): return f"(-{s.un()})"
        if s.eat('!'): return f"(not {s.un()})"
        return s.po(s.pr())
    def lst(s, c):
        o = []; s.d += 1
        while not s.is_(c): s.eat('mut'); o.append(s.ex()); s.eat(',')
        s.d -= 1; s.need(c); return ', '.join(o)
    def brace(s): s.need('{'); s.d += 1; e = s.ex(); s.pk(); s.d -= 1; s.skipnl(); s.need('}'); return e
    def pr(s):
        k, t = s.nx()
        if k == 'n': return re.sub(r'(f32|f64|u64|u32|i32)$', '', t)
        if k == 's': return t
        if t == '(': return '(' + s.lst(')') + ')'
        if t == '[': return '[' + s.lst(']') + ']'
        if t == 'if':
            c = s.ex(); a = s.brace(); s.need('else')
            b = s.pr() if s.is_('if') else s.brace()
            return f"({a} if {c} else {b})"
        if t == '|':
            a = []
            while not s.eat('|'): a.append(s.nx()[1]); s.need(':'); s.typ(); s.eat(',')
            if s.eat('->'): s.typ()
            return f"(lambda {', '.join(a)}: {s.brace()})"
        if t in ('true', 'false'): return t.capitalize()
        if t == 'bloodshot' or t == 'std':
            n = [t]
            while s.eat('.'): n.append(s.nx()[1])
            if t == 'bloodshot' and s.is_('{') :
                s.need('{'); s.d += 1; o = []
                while not s.is_('}'): q = s.nx()[1]; o.append(f"{q}={s.ex() if s.eat(':') else q}"); s.eat(',')
                s.d -= 1; s.need('}'); return f"S({', '.join(o)})"
            return 'BS.' + n[-1]
        if k == 'i': return t
        raise SyntaxError(f"{t} near {' '.join(x[1] for x in s.t[max(0, s.i - 25):s.i + 5])}")
    def po(s, a):
        while True:
            if s.is_('('): s.i += 1; a = f"{a}({s.lst(')')})"
            elif s.is_('['): s.i += 1; a = f"{a}[int({s.lst(']')})]"
            elif s.is_('.') : 
                s.i += 1; n = s.nx()[1]
                if n in ('to_f32', 'to_u64', 'to_u32', 'to_i32'): s.need('('); s.need(')'); a = f"float({a})" if n == 'to_f32' else f"int({a})"
                elif n == 'len' and s.is_('('): s.need('('); s.need(')'); a = f"nlen({a})"
                elif n == 'len': a = f"nlen({a})"
                elif n == 'view_of': s.need('('); s.need(')')
                elif n == 'push' and s.is_('('): a = f"{a}.append"
                else: a = f"{a}.{n}"
            else: return a
def convert(text): return P(text.replace('(t / 5).to_f32()', 'idiv(t, 5)')).top()
if __name__ == '__main__':
    import sys
    for f in sys.argv[1:]: print(convert(open(f).read()))
