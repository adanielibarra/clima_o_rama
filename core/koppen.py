"""Köppen-Geiger as in Peel et al. (2007), doi 10.5194/hess-11-1633-2007.

classify() returns (code, steps). Each step is (text key, args) for
i18n.tr, so that the reasoning can be shown in either language.
"""

AMJJAS = (3, 4, 5, 6, 7, 8)
ONDJFM = (9, 10, 11, 0, 1, 2)


def classify(t, p, cd=0.0):
    """t, p: twelve monthly values, January first (degrees C, mm).
    cd: coldest-month limit between C and D (0 in Peel; -3 in Köppen)."""
    mat, mapp = sum(t) / 12.0, sum(p)
    tc, th = min(t), max(t)
    n10 = sum(v > 10 for v in t)
    north = sum(t[i] for i in AMJJAS) >= sum(t[i] for i in ONDJFM)
    su, wi = (AMJJAS, ONDJFM) if north else (ONDJFM, AMJJAS)
    ps, pw = sum(p[i] for i in su), sum(p[i] for i in wi)
    share = 100.0 * ps / mapp if mapp > 0 else 50.0
    if share >= 70:
        thr = 2 * mat + 28
    elif share <= 30:
        thr = 2 * mat
    else:
        thr = 2 * mat + 14
    st = [("kg.half", ("kg.amjjas" if north else "kg.ondjfm", share)),
          ("kg.thr", (thr, 10 * thr, mapp))]

    if mapp < 10 * thr:
        code = "BW" if mapp < 5 * thr else "BS"
        st.append(("kg.bw" if code == "BW" else "kg.bs", (5 * thr,)))
        st.append(("kg.h" if mat >= 18 else "kg.k", (mat,)))
        return code + ("h" if mat >= 18 else "k"), st
    st.append(("kg.notb", ()))

    if tc >= 18:
        st.append(("kg.a", (tc,)))
        dry, lim = min(p), 100 - mapp / 25.0
        if dry >= 60:
            st.append(("kg.af", (dry,)))
            return "Af", st
        st.append(("kg.am" if dry >= lim else "kg.aw", (dry, lim)))
        return ("Am" if dry >= lim else "Aw"), st

    if th <= 10:
        st.append(("kg.et" if th > 0 else "kg.ef", (th,)))
        return ("ET" if th > 0 else "EF"), st

    group = "C" if tc > cd else "D"
    st.append(("kg.c" if group == "C" else "kg.d", (tc, cd)))
    psd, psw = min(p[i] for i in su), max(p[i] for i in su)
    pwd, pww = min(p[i] for i in wi), max(p[i] for i in wi)
    is_s = psd < 40 and psd < pww / 3.0
    is_w = pwd < psw / 10.0
    if is_s and is_w:  # tie-break of the paper
        is_s, is_w = ps <= pw, ps > pw
    if is_s:
        second = "s"
        st.append(("kg.s", (psd, pww)))
    elif is_w:
        second = "w"
        st.append(("kg.w", (pwd, psw)))
    else:
        second = "f"
        st.append(("kg.f", ()))
    if th >= 22:
        third = "a"
        st.append(("kg.ta", (th,)))
    elif n10 >= 4:
        third = "b"
        st.append(("kg.tb", (th, n10)))
    elif group == "D" and tc < -38:
        third = "d"
        st.append(("kg.td", (tc,)))
    else:
        third = "c"
        st.append(("kg.tc", (n10,)))
    return group + second + third, st
