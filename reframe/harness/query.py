"""Small explicit recursive-descent query language; no eval or SQL interpolation."""
import re
import json
from datetime import datetime, timedelta, timezone

FIELDS = {"id","goal","tag","type","status","attention","source","priority","created","updated"}
TOKEN = re.compile(r'\s*(?:(?P<quoted>"(?:\\.|[^"\\])*")|(?P<op>>=|<=|!=|[=:<>,()])|(?P<bare>[^\s=:<>,()!"]+))')

def compile_query(text, now=None):
    now = now or datetime.now(timezone.utc)
    tokens, p = [], 0
    while p < len(text):
        if not text[p:].strip(): break
        match = TOKEN.match(text,p)
        if not match: raise ValueError(f"query syntax at {p}")
        tokens.append((match.group(),match.lastgroup,match.group(match.lastgroup),p))
        p = match.end()
    i = 0
    def peek():
        if i == len(tokens): return ""
        return tokens[i][2].upper() if tokens[i][1] != "quoted" else "<quoted>"
    def take():
        nonlocal i
        if i == len(tokens): raise ValueError(f"unexpected query end at {len(text)}")
        t = tokens[i]; i += 1
        return t
    def expect(s):
        if peek() != s: raise ValueError(f"expected {s} at {tokens[i][3] if i<len(tokens) else len(text)}")
        take()
    def value():
        t = take()
        if t[1] == "op": raise ValueError(f"expected value at {t[3]}")
        return json.loads(t[2]) if t[1]=="quoted" else t[2]
    def predicate():
        first = take()
        if first[1] == "op": raise ValueError(f"expected predicate at {first[3]}")
        field = first[2].lower()
        op = peek()
        if first[1] == "quoted" or op not in {":","=","!=","<",">","<=",">=","IN","NOT"}:
            word = (json.loads(first[2]) if first[1]=="quoted" else first[2]).casefold()
            return lambda m,b: word in (m["title"]+"\n"+b).casefold()
        if field not in FIELDS: raise ValueError(f"unknown field {field} at {first[3]}")
        take()
        if op=="NOT": expect("IN"); op="NOT IN"
        if op in ("IN","NOT IN"):
            expect("("); vals=[value()]
            while peek()==",": take(); vals.append(value())
            expect(")")
        else: vals=[value()]
        if op in ("<",">","<=",">=") and field not in ("priority","created","updated"):
            raise ValueError(f"invalid comparator for {field}")
        def typed(v):
            if field=="priority":
                n=int(v)
                if not 0<=n<=100: raise ValueError("priority out of range")
                return n
            if field in ("created","updated"):
                if re.fullmatch(r"\d+d",v):
                    return now-timedelta(days=int(v[:-1]))
                d=datetime.fromisoformat(v)
                return d if d.tzinfo else d.replace(tzinfo=timezone.utc)
            from .model import CONTRACT
            enums={"status":CONTRACT["statuses"],"type":CONTRACT["types"],"attention":CONTRACT["attention"]}
            if field in enums and v.lower() not in enums[field]: raise ValueError(f"invalid {field}: {v}")
            return v.casefold()
        vals2=[typed(v) for v in vals]
        def test(m,b):
            if field=="tag": actual=[v.casefold() for v in m["tags"]]
            elif field=="source": actual=[m["source"]["type"].casefold(),str(m["source"].get("provider","")).casefold()]
            elif field=="priority": actual=[m.get("priority",50)]
            elif field in ("created","updated"): actual=[datetime.fromisoformat(m[field+"_at"])]
            else: actual=[str(m[field] if m.get(field) is not None else "none").casefold()]
            if field in ("created","updated") and op==":":
                return actual[0]>=vals2[0] if re.fullmatch(r"\d+d",vals[0]) else actual[0].date()==vals2[0].date()
            if op in (":","=","IN"): return any(v in vals2 for v in actual)
            if op in ("!=","NOT IN"): return not any(v in vals2 for v in actual)
            a,v=actual[0],vals2[0]
            return {"<":lambda:a<v,">":lambda:a>v,"<=":lambda:a<=v,">=":lambda:a>=v}[op]()
        return test
    def unary():
        if peek()=="NOT":
            take(); a=unary(); return lambda m,b:not a(m,b)
        if peek()=="(":
            take(); a=orexpr(); expect(")"); return a
        if peek() in ("AND","OR",")","IN",""): raise ValueError(f"unexpected token {peek()}")
        return predicate()
    def andexpr():
        a=unary()
        while peek() not in ("","OR",")"):
            if peek()=="AND": take()
            b=unary()
            a=(lambda a,b:lambda m,t:a(m,t) and b(m,t))(a,b)
        return a
    def orexpr():
        a=andexpr()
        while peek()=="OR":
            take(); b=andexpr()
            a=(lambda a,b:lambda m,t:a(m,t) or b(m,t))(a,b)
        return a
    if not tokens:return lambda m,b:True
    f=orexpr()
    if i!=len(tokens):raise ValueError(f"unexpected token at {tokens[i][3]}")
    return f
