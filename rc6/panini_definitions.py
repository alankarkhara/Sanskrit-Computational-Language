"""Bounded saṃjñā and vacana kernels: explicit grammatical premises only."""
RULES={
    "1.4.14":"attested final sup/tiṅ category licenses pada designation",
    "1.4.21":"ordinary explicitly counted plural (three or more)",
    "1.4.22":"ordinary explicitly counted dual or singular",
}
def pada(affix_class):
    if affix_class not in ("sup","tiṅ"):
        return dict(status="unsupported",designation=None)
    return dict(status="licensed",designation="pada",sutra="1.4.14",premise=affix_class)
def vacana(count,*,ordinary_counting):
    # No collective, honorific, lexical plural or special number inference.
    if ordinary_counting is not True or type(count) is not int or count<1:
        return dict(status="unsupported",vacana=None)
    return dict(status="licensed",vacana="ekavacana" if count==1 else "dvivacana" if count==2 else "bahuvacana",
                sutra="1.4.22" if count<=2 else "1.4.21",count=count)
