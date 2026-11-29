"""One module formats every number of the interface, the charts, the reports and the workbook (round 2, A1).

House standard version 4, Section 3:
  shares        percent, one decimal, rounded half up from the exact counts      50.8%
  differences   percentage points, two decimals, signed, the word "points"        +2.10 points
  p-values      four decimals; never 0, never scientific; "p < 0.0001" below      p = 0.0050
  statistics    two decimals with the name of the test                             Cochran's Q = 41.30
  counts        thousands separator, with the denominator where it belongs         1,212 of 2,400
  money         USD, two decimals, "of" the ceiling                                $5.10 of $42.00

Shares are rounded half up from the exact counts (house standard Section 3). Every other quantity is shown with
Python's fixed-decimal formatting of the exact value, the form the records of Study 1 and Study 2 print, so that
no shown value changes (round 2, A6). Zero has no sign ("-0" is never shown). Every string made here is recorded in SEEN, so that a test can prove that a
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
    """Fixed decimals as Python formats the exact value (the form of every 1.0.0 and Study 2 record, so no shown
    value changes); a zero has no sign."""
    v = float(value)
    s = f"{v:,.{places}f}"
    if float(s.replace(",", "")) == 0:
        s = s.lstrip("-")
    elif sign and v > 0:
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


def share_pct(percent) -> str:
    """A share already in percent."""
    if percent is None:
        return _rec("n/a")
    return _rec(f"{_round(_dec(percent), 1):.1f}%")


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
    v = float(p)
    s = f"{v:.4f}"                                   # as analysis_study2/STUDY1_REPRODUCTION.md prints it (A6)
    if v < 0.0001 or float(s) == 0:
        return _rec("< 0.0001")
    return _rec(s)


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
    s = f"${float(v):,.2f}"
    if ceiling is not None:
        s += f" of ${float(ceiling):,.2f}"
    return _rec(s)


def n_line(n, what: str = "scenarios") -> str:
    """n = 400 scenarios."""
    return _rec(f"n = {int(n):,} {what}")


# ---------------------------------------------------------------------------
# Table cells by kind (screen, reports, CSV, workbook)
# ---------------------------------------------------------------------------
# kind: (display, workbook value, workbook number format, header unit)
KINDS = ("share", "share_pct", "points", "points_prop", "p", "stat", "count", "int", "text", "money")
UNIT_HEADER = {"share": " (%)", "share_pct": " (%)", "points": " (points)", "points_prop": " (points)",
               "money": " (USD)"}
XLSX_FORMAT = {
    "share": "0.0", "share_pct": "0.0",
    "points": '+0.00;-0.00;0.00', "points_prop": '+0.00;-0.00;0.00',
    "p": '[<0.0001]"< 0.0001";0.0000',
    "stat": "0.00", "count": "#,##0", "int": "0", "money": "$#,##0.00",
}


def cell(v, kind: str) -> str:
    """The display string of a table cell."""
    if v is None:
        return ""
    if isinstance(v, bool):
        return "yes" if v else "no"
    if kind in (None, "text") or isinstance(v, str):
        return str(v)
    if kind == "share":
        return share(v)
    if kind == "share_pct":
        return share_pct(v)
    if kind == "points":
        return points(v)
    if kind == "points_prop":
        return points_from(v)
    if kind == "p":
        return p_value(v)
    if kind == "stat":
        return number(v)
    if kind in ("count", "int"):
        return count(v)
    if kind == "money":
        return money(v)
    return str(v)


def workbook_value(v, kind: str):
    """The exact value a workbook or CSV cell holds, in percent and percentage points."""
    if v is None or isinstance(v, (bool, str)):
        return v
    if kind in ("share", "points_prop"):
        return float(_dec(v) * 100)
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
