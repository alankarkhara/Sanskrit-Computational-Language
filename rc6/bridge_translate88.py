"""Explicit source-required nested bases. No target-form substitution."""
import re
from rc6.bridge_translate87 import Translator87, census, _tokens
from rc6.kashika_cert import call, literal, array

SLP = re.compile(r'[aAiIuUfFxXeEoOkgGNcCjJYwWqQRtTdDnpPbBmyrlvSzshMH]{1,80}\Z')

class Translator88(Translator87):
    def pin(self,expr,tokens):
        value=literal(self.resolve(tokens))
        if not SLP.fullmatch(value):raise ValueError('explicit unaccented nested SLP1 base required')
        if not expr.startswith(('(:kft ','(:tadDita ','(:strI ')) or not expr.endswith(')') or ' (require ' in expr:
            raise ValueError('closed single pin on an affix base required')
        return expr[:-1]+f' (require {value}))'

    def stem(self,xs,depth=0):
        if depth>12:raise ValueError('stem depth')
        x=self.resolve(xs)
        if len(x)==1:return super().stem(x,depth)
        # Exact .with_require("literal") or .with_artha(StriArtha::...) suffix.
        # Match only a full trailing call, not arbitrary chained Rust execution.
        for i in range(1,len(x)-4):
            if x[i:i+3]==['.','with_require','('] and x[-1]==')' and len(x[i+3:-1])==1:
                return self.pin(self.stem(x[:i],depth+1),x[i+3:-1])
            if x[i:i+3]==['.','with_artha','('] and x[-1]==')' and x[i+3:i+5]==['StriArtha','::'] and len(x[i+3:-1])==3:
                base=self.stem(x[:i],depth+1)
                if not base.startswith('(:strI ') or ' (arTa ' in base:raise ValueError('unsupported feminine artha chain')
                return base[:-1]+f' (arTa {self.e(x[i+3:-1])}))'
        n,a=call(x)
        if n in self.env:raise ValueError('shadowed stem helper')
        if n=='create_kta' and self.file=='kashika_2_1.rs' and len(a)==3:
            n='create_krdanta';a=[*a,['Krt','::','kta']]
        if n=='create_krdanta' and len(a)==4:
            q=f'(:kft {self.root(a[2],array(self.resolve(a[1])),depth=depth+1)} {self.krt(a[3])})'
            return self.pin(q,a[0])
        if n=='create_upapada_krdanta' and len(a)==5:
            q=f'(:kft {self.root(a[3],array(self.resolve(a[2])),depth=depth+1)} {self.krt(a[4])} (upapada {self.sup(a[1],depth=depth)}))'
            return self.pin(q,a[0])
        if n=='create_taddhitanta' and len(a)==3:
            return self.pin(f'(:tadDita {self.stem(a[1],depth+1)} {self.taddhita(a[2])})',a[0])
        if n=='create_stryanta' and len(a)==2:
            return self.pin(f'(:strI {self.stem(a[1],depth+1)})',a[0])
        return super().stem(x,depth)

def new_census(source):
    return census(source,candidate=Translator88,baseline=Translator87)
