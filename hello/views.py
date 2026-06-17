from django.shortcuts import render
from django.http import HttpResponse

import re


# Home page view - displays the main portal with links to sub-pages
def index(request):

    """
    Renders the main landing page with hero section and portal navigation cards.
    """
    context = {
        'page_title': 'Superdesign | The Design Agent',
        'active_page': 'home',
    }
    return render(request, 'index.html', context)


# Schooling page view - displays the 3D educational timeline
def schooling(request):
    """
    Renders the schooling journey page with 3D timeline and educational eras.
    """
    context = {
        'page_title': 'Educational Journey | Superdesign',
        'active_page': 'schooling',
    }
    return render(request, 'schooling.html', context)


# College page view - displays the 4-year college progression
def college(request):
    """
    Renders the college progression page with 4-year timeline and milestones.
    """
    context = {
        'page_title': 'College Progression | Superdesign',
        'active_page': 'college',
    }
    return render(request, 'college.html', context)


# About Me page view - displays professional profile and skills
def aboutme(request):
    """
    Renders the About Me page with professional profile, skills, and experience.
    """
    context = {
        'page_title': 'About Me | Superdesign',
        'active_page': 'aboutme',
    }
    return render(request, 'aboutme.html', context)
def resume_maker(request):
    """
    Renders the Resume Maker page with interactive resume builder interface.
    """
    context = {
        'page_title': 'Resume Maker | Superdesign',
        'active_page': 'resume_maker',
    }
    return render(request, 'resumemaker.html', context)
def calculator(request):
    """
    Renders the Calculator page with a functional calculator interface.
    """
    context = {
        'page_title': 'Calculator | Superdesign',
        'active_page': 'calculator',
    }
    return render(request, 'calculator.html', context)
def navbar(request):
    """
    Renders the Navbar page with the navigation bar component.
    """
    context = {
        'page_title': 'Navbar | Superdesign',
        'active_page': 'navbar',
    }
    return render(request, 'navbar.html', context)
def projects(request):
    """
    Renders the Projects page with a showcase of mini projects.
    """
    context = {
        'page_title': 'Projects | Superdesign',
        'active_page': 'projects',
    }
    return render(request, 'projects.html', context)


def indian_wealth_planner(request):
    """MOD-04: Indian Wealth Planner (Robo-Advisor mode).

    Expected POST inputs (exactly two):
      - total_amount: e.g. "4000" or "₹4,000" (₹ symbol and commas allowed)
      - risk_appetite: "Low" | "Medium" | "High"

    The engine hardcodes a risk-based allocation, fetches live pricing using:
      - yfinance for stocks/tickers
      - mftool for mutual fund schemes

    Then runs monthly compounding across the full duration (default: 5 years),
    producing timeline_data:
      timeline_data = [{'year': 1, 'value': ...}, {'year': 2, 'value': ...}]
    """

    import re
    import math


    try:
        import yfinance as yf  # type: ignore
    except Exception:  # pragma: no cover
        yf = None

    try:
        from mftool import Mftool  # type: ignore
    except Exception:  # pragma: no cover
        Mftool = None


    def _to_float(val, default=0.0):
        try:
            if val is None:
                return float(default)
            s = str(val).strip().replace(",", "")
            if s == "":
                return float(default)
            return float(s)
        except Exception:
            return float(default)

    def _to_int(val, default=0):
        try:
            return int(float(val))
        except Exception:
            return int(default)

    def _format_indian_number(n):
        n = int(round(n))
        sign = "-" if n < 0 else ""
        n = abs(n)
        s = str(n)
        if len(s) <= 3:
            return f"{sign}{s}"
        last3 = s[-3:]
        rest = s[:-3]
        parts = []
        while len(rest) > 2:
            parts.append(rest[-2:])
            rest = rest[:-2]
        if rest:
            parts.append(rest)
        return sign + ",".join(reversed(parts)) + "," + last3

    def _safe_monthly_growth(cagr_percent):
        # Convert CAGR% to effective monthly rate assuming compounding.
        cagr = _to_float(cagr_percent, 0.0) / 100.0
        if cagr <= 0:
            return 0.0
        years_factor = 1.0 / 12.0
        # Effective monthly rate from annual CAGR: (1+cagr)^(1/12)-1
        return (1.0 + cagr) ** years_factor - 1.0

    def _sentence_terminal_rate_from_text(_):
        # (unused placeholder to keep file changes minimal)
        return 0

    def _get_asset_rows(post):
        # Auto-detect indexed inputs asset_name_{i}/asset_weight_{i}
        rows = []
        i = 0
        while True:
            name_key = f"asset_name_{i}"
            weight_key = f"asset_weight_{i}"
            if name_key not in post and weight_key not in post:
                break
            asset_name = (post.get(name_key) or "").strip()
            asset_weight = _to_float(post.get(weight_key), default=0.0)
            if asset_name:
                rows.append((asset_name, asset_weight))
            i += 1
        return rows

    # Defaults for results rendering
    years_range = list(range(1, 31))

    if request.method != "POST":
        return render(
            request,
            "wealthplanner.html",
            {
                "page_title": "MOD-04 WealthPlanner | Superdesign",
                "active_page": "wealth_planner",
                "years_range": years_range,
                "timeline_data": [],
                "results": None,
            },
        )


    # POST input mode: total_amount + risk_appetite only
    raw_total = request.POST.get("total_amount")
    risk_choice_raw = request.POST.get("risk_appetite")

    total_amount = _to_float(raw_total, default=0.0)
    years = 5  # default duration (years)
    months = max(1, years * 12)

    # Normalize risk strings: allow "Low"/"Medium"/"High" (case-insensitive)
    risk_choice = (risk_choice_raw or "").strip().lower()

    if total_amount <= 0 or risk_choice not in {"low", "medium", "high"}:
        return render(
            request,
            "wealthplanner.html",
            {
                "page_title": "MOD-04 WealthPlanner | Superdesign",
                "active_page": "wealth_planner",
                "years_range": years_range,
                "timeline_data": [],
                "results": {"error": "Please provide a valid investment Amount and Risk (Low/Medium/High)."},
            },
        )


    def _default_cagr_for_mutual_fund(name: str):
        up = name.upper()
        equity_markers = ["EQUITY", "MID", "SMALL", "CAP", "OPPORTUNITIES", "NIFTY", "BANK", "FLEXI", "INDEX", "TOP 100", "PARAG"]
        debt_markers = ["DEBT", "LIQUID", "ULTRA", "SHORT DURATION", "GILT", "GOVT", "CREDIT", "MONEY MARKET"]
        if any(m in up for m in debt_markers):
            return 7.0
        if any(m in up for m in equity_markers):
            return 12.0
        return 12.0

    def _safe_monthly_growth_from_cagr(cagr_percent):
        cagr = _to_float(cagr_percent, 0.0) / 100.0
        if cagr <= 0:
            return 0.0
        return (1.0 + cagr) ** (1.0 / 12.0) - 1.0

    def _allocation_matrix(risk_choice_value: str):
        # Hardcoded Robo-Advisor allocations
        if risk_choice_value == "high":
            return [
                ("stock", "TATASTEEL.NS", 40.0, "TATASTEEL"),
                ("stock", "ZOMATO.NS", 30.0, "ZOMATO"),
                ("mutual", "Top Mutual Fund", 30.0, "Top Mutual Fund"),
            ]
        if risk_choice_value == "medium":
            return [
                ("stock", "RELIANCE.NS", 40.0, "RELIANCE"),
                ("stock", "INFY.NS", 30.0, "INFY"),
                ("mutual", "Top Mutual Fund", 30.0, "Top Mutual Fund"),
            ]
        # low
        return [
            ("mutual", "HDFC Top 100", 40.0, "HDFC Top 100"),
            ("stock", "TCS.NS", 30.0, "TCS"),
            ("mutual", "HDFC Debt", 30.0, "HDFC Debt"),
        ]


    def _compute_stock_cagr_and_live_price(ticker: str):
        if yf is None:
            return 0.0, None, ticker
        try:
            t = yf.Ticker(ticker)
            hist = t.history(period="5y", interval="1mo")
            if hist is None or hist.empty:
                return 0.0, None, ticker

            first = hist["Close"].iloc[0]
            last = hist["Close"].iloc[-1]
            if first is None or last is None or float(first) <= 0:
                return 0.0, None, ticker

            years_est = max(1.0, (len(hist) / 12.0))
            cagr_percent = ((float(last) / float(first)) ** (1.0 / years_est) - 1.0) * 100.0

            live_price = None
            company_name = None
            try:
                info = getattr(t, "info", None) or {}
                live_price = info.get("regularMarketPrice")
                company_name = info.get("longName") or info.get("shortName")
            except Exception:
                live_price = None

            if live_price is None:
                try:
                    live_price = float(last)
                except Exception:
                    live_price = None

            return cagr_percent, live_price, company_name or ticker
        except Exception:
            return 0.0, None, ticker

    def _compute_mutual_nav_and_defaults(scheme_query: str):
        cagr_percent = _default_cagr_for_mutual_fund(scheme_query)
        if Mftool is None:
            return None, scheme_query, cagr_percent
        try:
            mft = Mftool()
            candidates = mft.search_schemes(scheme_query)
            if not candidates:
                return None, scheme_query, cagr_percent
            cand0 = candidates[0]
            scheme_code = cand0.get("scheme_code") or cand0.get("schemeCode") or cand0.get("code")
            display_name = cand0.get("scheme_name") or cand0.get("schemeName") or cand0.get("name") or scheme_query
            if not scheme_code:
                scheme_code = str(cand0)
            quote = mft.get_scheme_quote(scheme_code)
            nav = None
            if isinstance(quote, dict):
                nav = quote.get("nav") or quote.get("NAV") or quote.get("unit_price")
            return nav, display_name, cagr_percent
        except Exception:
            return None, scheme_query, cagr_percent

    matrix = _allocation_matrix(risk_choice)

    asset_cards = []
    total_final = 0.0

    # For output sentence, we need one stock + one mutual card
    stock_card = None
    mutual_card = None

    # Build year-by-year timeline for total portfolio value.
    # We compute compounding for each bucket month-by-month, then sum at each year end.
    timeline_values_by_year = {y: 0.0 for y in range(1, years + 1)}

    # Store per-asset parameters so we can compute both cards and timeline.
    allocations = []

    for asset_type, query, weight, display_fallback in matrix:
        bucket_initial = total_amount * (weight / 100.0)


        if asset_type == "stock":
            cagr_percent, live_price, company_name = _compute_stock_cagr_and_live_price(query)
            if cagr_percent <= 0:
                cagr_percent = 12.0
            monthly_rate = _safe_monthly_growth_from_cagr(cagr_percent)

            allocations.append(
                {
                    "type": "stock",
                    "query": query,
                    "bucket_initial": bucket_initial,
                    "monthly_rate": monthly_rate,
                    "cagr_percent": cagr_percent,
                    "live_price": live_price,
                    "display_name": company_name or display_fallback,
                }
            )

        else:
            nav, display_name, cagr_percent = _compute_mutual_nav_and_defaults(query)
            if cagr_percent <= 0:
                cagr_percent = _default_cagr_for_mutual_fund(query)
            monthly_rate = _safe_monthly_growth_from_cagr(cagr_percent)

            allocations.append(
                {
                    "type": "mutual",
                    "query": query,
                    "bucket_initial": bucket_initial,
                    "monthly_rate": monthly_rate,
                    "cagr_percent": cagr_percent,
                    "nav": nav,
                    "display_name": display_name,
                }
            )

    # Month-by-month timeline aggregation
    total_final = 0.0
    for alloc in allocations:
        value = alloc["bucket_initial"]
        for m in range(1, months + 1):
            value = value * (1.0 + alloc["monthly_rate"])
            # end of each year
            year_index = m // 12
            if year_index in timeline_values_by_year:
                timeline_values_by_year[year_index] += value
        total_final += value

    # Create timeline_data for template
    def _format_compact_rupees(n: float) -> str:
        n_int = int(round(n))
        abs_n = abs(n_int)
        sign = "-" if n_int < 0 else ""
        if abs_n >= 10000000:  # Crores
            return f"{sign}{abs_n/10000000:.2f} Cr"
        if abs_n >= 100000:  # Lakhs
            return f"{sign}{abs_n/100000:.2f} Lakh"
        return f"{sign}{abs_n:,}"

    initial_principal_total = total_amount if total_amount > 0 else 1.0


    timeline_data = []
    for y in range(1, years + 1):
        val = timeline_values_by_year[y]
        growth_pct = ((val - initial_principal_total) / initial_principal_total) * 100.0
        growth_tag = f"+{growth_pct:.1f}%"
        # value_perc used for computing tag; keep it for template compatibility
        timeline_data.append({
            "year": y,
            "value": val,
            "value_formatted": _format_compact_rupees(val),
            "value_perc": growth_pct,
            "growth_tag": growth_tag,
        })


    # Build granular asset cards (use the final bucket value per allocation)
    for alloc in allocations:
        bucket_initial = alloc["bucket_initial"]

        # Recompute final value for card accuracy
        value = bucket_initial
        for _m in range(months):
            value = value * (1.0 + alloc["monthly_rate"])

        if alloc["type"] == "stock":
            card = {
                "label": alloc["query"],
                "display_name": alloc["display_name"],
                "source_type": "yfinance (stock/ETF)",
                "initial_principal": int(round(bucket_initial)),
                "cagr_percent": f"{alloc['cagr_percent']:.2f}",
                "final_wealth": int(round(value)),
                "live_price": alloc.get("live_price"),
            }
            asset_cards.append(card)
            if stock_card is None:
                stock_card = card
        else:
            card = {
                "label": alloc["query"],
                "display_name": alloc["display_name"],
                "source_type": "mftool (AMFI mutual fund)",
                "initial_principal": int(round(bucket_initial)),
                "cagr_percent": f"{alloc['cagr_percent']:.2f}",
                "final_wealth": int(round(value)),
                "nav": alloc.get("nav"),
            }
            asset_cards.append(card)
            if mutual_card is None:
                mutual_card = card

    total_deposited = total_amount

    total_gains = max(0.0, total_final - total_deposited)


    if stock_card and mutual_card:
        stock_money = stock_card["initial_principal"]
        mutual_money = mutual_card["initial_principal"]
        stock_name = stock_card["display_name"]
        mutual_name = mutual_card["display_name"]
        stock_price = stock_card.get("live_price")
        mutual_nav = mutual_card.get("nav")

        if stock_price is not None and mutual_nav is not None:
            recommendation_sentence = (
                f"Based on your budget, we recommend investing ₹{stock_money} into {stock_name} "
                f"at a live price of ₹{int(round(float(stock_price)))} and ₹{mutual_money} into {mutual_name} "
                f"at a live NAV of ₹{int(round(float(mutual_nav)))}."
            )
        else:
            recommendation_sentence = (
                f"Based on your budget, we recommend investing ₹{stock_money} into {stock_name} "
                f"and ₹{mutual_money} into {mutual_name} (live price/NAV unavailable)."
            )
    else:
        recommendation_sentence = "Based on your budget, we created an automated allocation."

    results = {
        "total_future_wealth": _format_indian_number(total_final),
        "total_deposited": int(round(total_deposited)),
        "total_gains": int(round(total_gains)),
        "asset_cards": asset_cards,
        "recommendation_sentence": recommendation_sentence,
        "years_used": years,
        "risk_appetite": risk_choice,
    }

    # timeline_data must be a clean list as specified
    timeline_data = [{"year": d["year"], "value": d["value"]} for d in timeline_data]
    # Template can display the raw numeric value using floatformat.


    return render(
        request,
        "wealthplanner.html",
        {
            "page_title": "MOD-04 WealthPlanner | Superdesign",
            "active_page": "wealth_planner",
            "years_range": years_range,
            "timeline_data": timeline_data,
            "results": results,
        },
    )





def doc_intel(request):
    """DocIntel (Document Intelligence Dashboard).


    Accepts a file upload under request.FILES['document'] and computes basic
    text metrics + uppercase developer keyword signals.
    """

    # Pure Python processing helpers
    def _extract_text_from_uploaded_file(uploaded_file):
        raw = uploaded_file.read()
        if raw is None:
            return ""
        if isinstance(raw, bytes):
            # Try UTF-8 first; fall back to latin-1 to avoid hard failures.
            try:
                return raw.decode("utf-8")
            except UnicodeDecodeError:
                return raw.decode("latin-1", errors="ignore")
        return str(raw)

    def _sentence_count(text):
        # Count sentences by common terminal punctuation.
        # Filters out cases where the text is empty/whitespace.
        if not text or not text.strip():
            return 0
        matches = re.findall(r"[.!?]+\s*", text)
        return len(matches)

    def _keyword_counts_upper(text, keywords):
        # Exact uppercase developer keyword detection.
        # Counts occurrences of each keyword as substrings (case-insensitive input
        # is normalized to upper before counting).
        upper = text.upper()
        results = []
        for kw in keywords:
            results.append({
                "name": kw,
                "count": upper.count(kw),
            })
        return results

    page_context = {
        "page_title": "DocIntel | Superdesign",
        "active_page": "docintel",
        "metrics": None,
    }

    if request.method == "POST":
        uploaded = request.FILES.get("document")
        if uploaded:
            text = _extract_text_from_uploaded_file(uploaded)

            # Metrics
            # Word count: simple whitespace tokenization.
            word_count = len(re.findall(r"\b\w+\b", text))
            char_count = len(text)
            sentence_count = _sentence_count(text)

            # Developer keywords
            keywords = ["PYTHON", "DJANGO", "JAVASCRIPT", "TAILWIND"]
            keyword_counts = _keyword_counts_upper(text, keywords)

            page_context["metrics"] = {
                "word_count": word_count,
                "char_count": char_count,
                "sentence_count": sentence_count,
                "keywords": keyword_counts,
            }

    return render(request, "docintel.html", page_context)

