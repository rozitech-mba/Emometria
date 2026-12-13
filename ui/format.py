"""One module formats every number of the interface, the charts, the reports and the workbook (round 2, A1).

House standard version 4, Section 3:
  shares        percent, one decimal, rounded half up from the exact counts      50.8%
  differences   percentage points, two decimals, signed, the word "points"        +2.10 points
  p-values      four decimals; never 0, never scientific; "p < 0.0001" below      p = 0.0050
  statistics    two decimals with the name of the test                             Cochran's Q = 41.30
  counts        thousands separator, with the denominator where it belongs         1,212 of 2,400
  money         USD, two decimals, "of" the ceiling                                $5.10 of $42.00

Shares are rounded half up from the exact counts; every other number is rounded half up on its decimal value, as a
spreadsheet does, so that a screen, a report and a workbook cell show the same digits (house standard version 5,
Section 3; round 3, A2). A permutation p-value is printed exactly as its fraction gives it, with five decimals.
Zero has no sign ("-0" is never shown). A cell under a header that names the unit does not repeat it (round 3, E6). Every string made here is recorded in SEEN, so that a test can prove that a
number on a chart or in a table passed through this module.

The workbook keeps exact values in its cells and shows them through the number formats of XLSX_FORMAT; the unit
convention there is percent and percentage points, with the unit in the column header (UNIT_HEADER).
"""

from __future__ import annotations

from decimal import ROUND_HALF_UP, Decimal
from fractions import Fraction

SEEN: set = set()


def _rec(s: str) -> str:
    SEEN.add(s)
    return s


def _dec(value) -> Decimal:
    """The exact decimal of a value: a Fraction exactly, a float by its shortest representation."""
    if isinstance(value, Decimal):
        return value
    if isinstance(value, Fraction):
        return Decimal(value.numerator) / Decimal(value.denominator)
    if isinstance(value, bool):
        return Decimal(int(value))
    if isinstance(value, int):
        return Decimal(value)
    if hasattr(value, "item"):                       # numpy scalars
        value = value.item()
    if isinstance(value, float):
        return Decimal(repr(value))
    return Decimal(value)


def _round(value: Decimal, places: int) -> Decimal:
    q = Decimal(1).scaleb(-places)
    r = value.quantize(q, rounding=ROUND_HALF_UP)
    return r.copy_abs() if r == 0 else r          # never a signed zero


def _num(value, places: int, sign: bool = False) -> str:
    """Rounded half up on the decimal value, as a spreadsheet does (house standard version 5, Section 3);
    a zero has no sign."""
    r = _round(_dec(value), places)
    s = f"{r:,.{places}f}"
    if sign and r > 0:
        s = "+" + s
    return s


# ---------------------------------------------------------------------------
# Shares
# ---------------------------------------------------------------------------
def share_value(proportion=None, count=None, total=None) -> Decimal | None:
    """Percent rounded half up to one decimal: from the exact counts where given, else from the proportion."""
    if count is not None and total:
        exact = _dec(Fraction(int(count), int(total))) * 100
    elif proportion is not None:
        exact = _dec(proportion) * 100
    else:
        return None
    return _round(exact, 1)


def share(proportion=None, count=None, total=None, unit: bool = True) -> str:
    v = share_value(proportion, count, total)
    if v is None:
        return _rec("n/a")
    return _rec(f"{v:.1f}%" if unit else f"{v:.1f}")


def share_pct(percent, unit: bool = True) -> str:
    """A share already in percent."""
    if percent is None:
        return _rec("n/a")
    s = f"{_round(_dec(percent), 1):.1f}"
    return _rec(s + "%" if unit else s)


def count_share(count, total) -> str:
    """1,218 of 2,400 (50.8%)."""
    return _rec(f"{count_of(count, total)} ({share(count=count, total=total)})")


# ---------------------------------------------------------------------------
# Differences in percentage points
# ---------------------------------------------------------------------------
def points(pp, unit: bool = True) -> str:
    """A difference already in percentage points: +2.10 points."""
    if pp is None:
        return _rec("n/a")
    s = _num(_dec(pp), 2, sign=True)
    return _rec(f"{s} points" if unit else s)


def points_from(diff_proportion, unit: bool = True) -> str:
    """A difference of two proportions, shown in percentage points."""
    if diff_proportion is None:
        return _rec("n/a")
    return points(_dec(diff_proportion) * 100, unit)


def interval(lo_pp, hi_pp) -> str:
    """[0.69, 3.54] in percentage points (no sign on the bounds, as in the house standard example)."""
    return _rec(f"[{_num(_dec(lo_pp), 2)}, {_num(_dec(hi_pp), 2)}]")


def points_with_interval(pp, lo_pp, hi_pp) -> str:
    return _rec(f"{points(pp)} {interval(lo_pp, hi_pp)}")


# ---------------------------------------------------------------------------
# p-values, statistics, counts, money
# ---------------------------------------------------------------------------
P_FLOOR = Decimal("0.0001")


def p_value(p) -> str:
    """0.0050, or < 0.0001; never 0 and never scientific notation."""
    if p is None:
        return _rec("n/a")
    d = _dec(p)
    if d < P_FLOOR:
        return _rec("< 0.0001")
    return _rec(f"{_round(d, 4):.4f}")              # half up on the decimal value, as a spreadsheet does


def perm_p_value(p) -> str:
    """A permutation p-value exactly as its fraction gives it, five decimals: (1 + 100) / (19,999 + 1) = 0.00505.
    A fraction with denominator 20,000 has at most five decimals, so nothing is rounded."""
    if p is None:
        return _rec("n/a")
    d = _dec(p)
    if d <= 0:
        return _rec("< 0.00005")
    return _rec(f"{_round(d, 5):.5f}")


def perm_p(pv) -> str:
    """p = 0.00505 (a permutation p-value)."""
    return _rec("p n/a" if pv is None else f"p = {perm_p_value(pv)}")


def p(pv) -> str:
    """p = 0.0050 or p < 0.0001."""
    v = p_value(pv)
    return _rec("p n/a" if v == "n/a" else ("p " + v if v.startswith("<") else "p = " + v))


def number(v, places: int = 2) -> str:
    """A statistic or an effect size: two decimals, no signed zero."""
    if v is None:
        return _rec("n/a")
    return _rec(_num(_dec(v), places))


def stat(name: str, v, places: int = 2) -> str:
    return _rec(f"{name} = {number(v, places)}")


def count(n) -> str:
    if n is None:
        return _rec("n/a")
    return _rec(f"{int(n):,}")


def count_of(n, total) -> str:
    return _rec(f"{int(n):,} of {int(total):,}")


def signed_count(n) -> str:
    """+260, -21, 0 (counts in an account)."""
    n = int(n)
    return _rec(f"+{n:,}" if n > 0 else f"{n:,}")


def money(v, ceiling=None) -> str:
    if v is None:
        return _rec("not available")
    s = f"${_round(_dec(v), 2):,.2f}"
    if ceiling is not None:
        s += f" of ${_round(_dec(ceiling), 2):,.2f}"
    return _rec(s)


def n_line(n, what: str = "scenarios") -> str:
    """n = 400 scenarios."""
    return _rec(f"n = {int(n):,} {what}")


# ---------------------------------------------------------------------------
# Table cells by kind (screen, reports, CSV, workbook)
# ---------------------------------------------------------------------------
# kind: (display, workbook value, workbook number format, header unit). "share_shown" is a share whose unit the
# title of its card names once (a small screen table), so its header carries no unit; "points_shown" is the same
# for a difference or an interval in points whose card subtitle names the unit (the Study 2 views, W2_002 D1).
KINDS = ("share_shown", "share", "share_pct", "points", "points_shown", "points_prop", "p", "perm_p", "stat", "count",
         "int", "text", "money")
UNIT_HEADER = {"share": " (%)", "share_pct": " (%)", "points": " (points)", "points_prop": " (points)",
               "money": " (USD)"}
XLSX_FORMAT = {
    "share": "0.0", "share_pct": "0.0",
    "points": '+0.00;-0.00;0.00', "points_prop": '+0.00;-0.00;0.00',
    "p": '[<0.0001]"< 0.0001";0.0000', "perm_p": "0.00000",
    "stat": "0.00", "count": "#,##0", "int": "0", "money": "$#,##0.00",
}


def cell(v, kind: str) -> str:
    """The display string of a table cell; the header names the unit, so the cell does not repeat it (E6)."""
    if v is None:
        return ""
    if isinstance(v, bool):
        return "yes" if v else "no"
    if kind in (None, "text") or isinstance(v, str):
        return str(v)
    if kind in ("share", "share_shown"):
        return share(v, unit=False)
    if kind == "share_pct":
        return share_pct(v, unit=False)
    if kind in ("points", "points_shown"):
        return points(v, unit=False)
    if kind == "points_prop":
        return points_from(v, unit=False)
    if kind == "p":
        return p_value(v)
    if kind == "perm_p":
        return perm_p_value(v)
    if kind == "stat":
        return number(v)
    if kind in ("count", "int"):
        return count(v)
    if kind == "count_or_stat":
        return count(v) if float(v).is_integer() else number(v)
    if kind == "money":
        return money(v)
    return str(v)


def workbook_value(v, kind: str):
    """The exact value a workbook or CSV cell holds, in percent and percentage points (E9: no float noise; a
    difference of two shares with denominators up to 9,600 is exact to twelve decimals)."""
    if v is None or isinstance(v, (bool, str)):
        return v
    if kind in ("share", "points_prop"):
        return float((_dec(v) * 100).quantize(Decimal("1e-12"), rounding=ROUND_HALF_UP).normalize())
    if isinstance(v, float):
        return float(_dec(v).quantize(Decimal("1e-12"), rounding=ROUND_HALF_UP).normalize())
    return v


def header(name: str, kind: str) -> str:
    return name + UNIT_HEADER.get(kind, "") if kind in UNIT_HEADER and not name.endswith(UNIT_HEADER[kind]) else name


# ---------------------------------------------------------------------------
# Axis tick formatters (matplotlib), so that tick labels pass through here as well
# ---------------------------------------------------------------------------
def axis_percent(top_is_fraction: bool = False):
    from matplotlib.ticker import FuncFormatter
    return FuncFormatter(lambda v, _pos: _rec(f"{_round(_dec(v * 100 if top_is_fraction else v), 0):.0f}%"))


def axis_points():
    from matplotlib.ticker import FuncFormatter
    return FuncFormatter(lambda v, _pos: _rec(_num(_dec(v), 0, sign=True)))


def axis_count():
    from matplotlib.ticker import FuncFormatter
    return FuncFormatter(lambda v, _pos: _rec(f"{int(round(v)):,}"))


def axis_number(places: int = 1):
    from matplotlib.ticker import FuncFormatter
    return FuncFormatter(lambda v, _pos: _rec(_num(_dec(v), places)))
