import frappe
from frappe import _
import requests
import traceback
from frappe.utils import today

# Currency names for display
CURRENCY_NAMES = {
    "USD": "US Dollar ($)",
    "EUR": "Euro (€)",
    "GBP": "British Pound (£)",
    "INR": "Indian Rupee (₹)",
    "AED": "UAE Dirham (د.إ)",
    "SAR": "Saudi Riyal (﷼)",
    "JPY": "Japanese Yen (¥)",
    "CNY": "Chinese Yuan (¥)",
    "AUD": "Australian Dollar (A$)",
    "CAD": "Canadian Dollar (C$)",
    "CHF": "Swiss Franc (CHF)",
    "SGD": "Singapore Dollar (S$)",
    "HKD": "Hong Kong Dollar (HK$)",
    "KRW": "South Korean Won (₩)",
    "MXN": "Mexican Peso (MX$)",
    "BRL": "Brazilian Real (R$)",
    "ZAR": "South African Rand (R)",
    "RUB": "Russian Ruble (₽)",
    "TRY": "Turkish Lira (₺)",
    "THB": "Thai Baht (฿)",
    "MYR": "Malaysian Ringgit (RM)",
    "IDR": "Indonesian Rupiah (Rp)",
    "PHP": "Philippine Peso (₱)",
    "PKR": "Pakistani Rupee (Rs)",
    "BDT": "Bangladeshi Taka (৳)",
    "VND": "Vietnamese Dong (₫)",
    "EGP": "Egyptian Pound (E£)",
    "NGN": "Nigerian Naira (₦)",
    "KES": "Kenyan Shilling (KSh)",
    "NZD": "New Zealand Dollar (NZ$)",
    "SEK": "Swedish Krona (kr)",
    "NOK": "Norwegian Krone (kr)",
    "DKK": "Danish Krone (kr)",
    "PLN": "Polish Zloty (zł)",
    "CZK": "Czech Koruna (Kč)",
    "HUF": "Hungarian Forint (Ft)",
    "ILS": "Israeli Shekel (₪)",
    "CLP": "Chilean Peso (CL$)",
    "ARS": "Argentine Peso (AR$)",
    "COP": "Colombian Peso (CO$)",
    "PEN": "Peruvian Sol (S/)",
    "TWD": "Taiwan Dollar (NT$)",
    "QAR": "Qatari Riyal (QR)",
    "KWD": "Kuwaiti Dinar (KD)",
    "BHD": "Bahraini Dinar (BD)",
    "OMR": "Omani Rial (OMR)",
    "JOD": "Jordanian Dinar (JD)",
    "LKR": "Sri Lankan Rupee (Rs)",
    "NPR": "Nepalese Rupee (Rs)",
    "MMK": "Myanmar Kyat (K)",
    "KHR": "Cambodian Riel (៛)",
    "LAK": "Lao Kip (₭)",
    "BND": "Brunei Dollar (B$)",
    "MAD": "Moroccan Dirham (MAD)",
    "TND": "Tunisian Dinar (TND)",
    "DZD": "Algerian Dinar (DA)",
    "GHS": "Ghanaian Cedi (GH₵)",
    "UGX": "Ugandan Shilling (USh)",
    "TZS": "Tanzanian Shilling (TSh)",
    "RWF": "Rwandan Franc (RF)",
    "ETB": "Ethiopian Birr (Br)",
    "XOF": "West African CFA (CFA)",
    "XAF": "Central African CFA (FCFA)",
    "AFN": "Afghan Afghani (؋)",
    "ALL": "Albanian Lek (L)",
    "AMD": "Armenian Dram (֏)",
    "ANG": "Netherlands Antillean Guilder (ƒ)",
    "AOA": "Angolan Kwanza (Kz)",
    "AWG": "Aruban Florin (ƒ)",
    "AZN": "Azerbaijani Manat (₼)",
    "BAM": "Bosnia-Herzegovina Mark (KM)",
    "BBD": "Barbadian Dollar (Bds$)",
    "BGN": "Bulgarian Lev (лв)",
    "BIF": "Burundian Franc (FBu)",
    "BMD": "Bermudan Dollar (BD$)",
    "BOB": "Bolivian Boliviano (Bs.)",
    "BSD": "Bahamian Dollar (B$)",
    "BTN": "Bhutanese Ngultrum (Nu.)",
    "BWP": "Botswanan Pula (P)",
    "BYN": "Belarusian Ruble (Br)",
    "BZD": "Belize Dollar (BZ$)",
    "CDF": "Congolese Franc (FC)",
    "CRC": "Costa Rican Colón (₡)",
    "CUP": "Cuban Peso (₱)",
    "CVE": "Cape Verdean Escudo ($)",
    "DJF": "Djiboutian Franc (Fdj)",
    "DOP": "Dominican Peso (RD$)",
    "ERN": "Eritrean Nakfa (Nfk)",
    "FJD": "Fijian Dollar (FJ$)",
    "FKP": "Falkland Islands Pound (£)",
    "GEL": "Georgian Lari (₾)",
    "GIP": "Gibraltar Pound (£)",
    "GMD": "Gambian Dalasi (D)",
    "GNF": "Guinean Franc (FG)",
    "GTQ": "Guatemalan Quetzal (Q)",
    "GYD": "Guyanaese Dollar (G$)",
    "HNL": "Honduran Lempira (L)",
    "HRK": "Croatian Kuna (kn)",
    "HTG": "Haitian Gourde (G)",
    "IQD": "Iraqi Dinar (ع.د)",
    "IRR": "Iranian Rial (﷼)",
    "ISK": "Icelandic Króna (kr)",
    "JMD": "Jamaican Dollar (J$)",
    "KGS": "Kyrgystani Som (с)",
    "KMF": "Comorian Franc (CF)",
    "KPW": "North Korean Won (₩)",
    "KYD": "Cayman Islands Dollar (CI$)",
    "KZT": "Kazakhstani Tenge (₸)",
    "LBP": "Lebanese Pound (ل.ل)",
    "LRD": "Liberian Dollar (L$)",
    "LSL": "Lesotho Loti (L)",
    "LYD": "Libyan Dinar (LD)",
    "MDL": "Moldovan Leu (L)",
    "MGA": "Malagasy Ariary (Ar)",
    "MKD": "Macedonian Denar (ден)",
    "MNT": "Mongolian Tugrik (₮)",
    "MOP": "Macanese Pataca (MOP$)",
    "MRU": "Mauritanian Ouguiya (UM)",
    "MUR": "Mauritian Rupee (₨)",
    "MVR": "Maldivian Rufiyaa (Rf)",
    "MWK": "Malawian Kwacha (MK)",
    "MZN": "Mozambican Metical (MT)",
    "NAD": "Namibian Dollar (N$)",
    "NIO": "Nicaraguan Córdoba (C$)",
    "PAB": "Panamanian Balboa (B/.)",
    "PGK": "Papua New Guinean Kina (K)",
    "PYG": "Paraguayan Guarani (₲)",
    "RON": "Romanian Leu (lei)",
    "RSD": "Serbian Dinar (дин.)",
    "SCR": "Seychellois Rupee (₨)",
    "SDG": "Sudanese Pound (ج.س.)",
    "SHP": "Saint Helena Pound (£)",
    "SLL": "Sierra Leonean Leone (Le)",
    "SOS": "Somali Shilling (S)",
    "SRD": "Surinamese Dollar (SRD)",
    "SSP": "South Sudanese Pound (£)",
    "STN": "São Tomé and Príncipe Dobra (Db)",
    "SVC": "Salvadoran Colón (₡)",
    "SYP": "Syrian Pound (£S)",
    "SZL": "Swazi Lilangeni (L)",
    "TJS": "Tajikistani Somoni (SM)",
    "TMT": "Turkmenistani Manat (T)",
    "TOP": "Tongan Pa'anga (T$)",
    "TTD": "Trinidad and Tobago Dollar (TT$)",
    "UAH": "Ukrainian Hryvnia (₴)",
    "UYU": "Uruguayan Peso ($U)",
    "UZS": "Uzbekistan Som (so'm)",
    "VES": "Venezuelan Bolívar (Bs.S)",
    "VUV": "Vanuatu Vatu (VT)",
    "WST": "Samoan Tala (WS$)",
    "XCD": "East Caribbean Dollar (EC$)",
    "YER": "Yemeni Rial (﷼)",
    "ZMW": "Zambian Kwacha (ZK)",
    "ZWL": "Zimbabwean Dollar (Z$)",
}

# Fallback static exchange rates (base: USD) - used when API fails
# Updated: December 17, 2025
FALLBACK_RATES = {
    "USD": 1.0, "EUR": 0.96, "GBP": 0.79, "INR": 85.00, "AED": 3.67,
    "SAR": 3.75, "JPY": 154.0, "CNY": 7.28, "AUD": 1.61, "CAD": 1.44,
    "CHF": 0.90, "SGD": 1.35, "HKD": 7.78, "KRW": 1450.0, "MXN": 20.15,
    "BRL": 6.10, "ZAR": 18.20, "RUB": 105.0, "TRY": 35.20, "THB": 34.80,
    "MYR": 4.48, "IDR": 16100.0, "PHP": 58.50, "PKR": 278.0, "BDT": 119.50,
    "VND": 25400.0, "EGP": 50.85, "NGN": 1550.0, "KES": 154.0, "NZD": 1.78,
    "SEK": 11.05, "NOK": 11.35, "DKK": 7.15, "PLN": 4.10, "CZK": 24.20,
    "HUF": 400.0, "ILS": 3.65, "CLP": 980.0, "ARS": 1015.0, "COP": 4380.0,
    "PEN": 3.78, "TWD": 32.70, "QAR": 3.64, "KWD": 0.31, "BHD": 0.38,
    "OMR": 0.38, "JOD": 0.71, "LKR": 295.0, "NPR": 135.0,
}

# Cache key includes today's date for automatic daily refresh
CACHE_KEY = "currency_exchange_rates_" + today()
CACHE_EXPIRY = 600  # 10 minutes (shorter TTL for faster responses)


def get_cached_rates():
    """Get rates from cache if available"""
    return frappe.cache().get_value(CACHE_KEY)


def set_cached_rates(rates_data):
    """Store rates in cache"""
    frappe.cache().set_value(CACHE_KEY, rates_data, expires_in_sec=CACHE_EXPIRY)


def fetch_live_rates():
    """
    Fetch live exchange rates from multiple providers and return an aggregated consensus.

    Strategy:
    - Attempt ERPNext configured Currency Exchange (if ERPNext is installed and configured). This is admin-controllable.
    - Attempt admin-configured `exchange_provider_url` (site config) if present.
    - Query a set of reliable public providers (fawazahmed0, open.er-api, exchangerate.host when accessible).
    - Aggregate the available USD→INR values and compute a median for stability.

    Returns a dict with keys:
      - rates: dict (base USD mapping including 'INR')
      - last_updated: str (timestamp or combined)
      - source: str ('erpnext', 'aggregated', 'provider:<url>' or fallback)
      - sources: dict of provider->value for transparency
    """
    sources = {}

    # 1) ERPNext Currency Exchange Settings (if available)
    try:
        from erpnext.setup.utils import get_exchange_rate as erp_get
        from frappe.utils import today as _today
        erp_rate = erp_get('USD', 'INR', _today())
        if erp_rate and float(erp_rate) > 1:
            sources['erpnext'] = float(erp_rate)
    except Exception:
        # Not fatal if ERPNext not installed or not configured
        pass

    # 2) Configured provider in site config
    try:
        conf = frappe.get_conf() or {}
        provider_url = conf.get("exchange_provider_url") or conf.get("preferred_exchange_provider_url")
        provider_api_key = conf.get("exchange_provider_api_key") or conf.get("preferred_exchange_api_key")

        if provider_url:
            try:
                # Allow API key substitution in URL
                url = provider_url.format(api_key=provider_api_key or "")

                # Support custom headers from site config (e.g., Apyhub requires header auth)
                provider_headers = conf.get('exchange_provider_headers') or {}
                # If provider_api_key set, replace placeholder {api_key} in header values too
                if provider_api_key and isinstance(provider_headers, dict):
                    provider_headers = {k: (v.format(api_key=provider_api_key) if isinstance(v, str) else v) for k, v in provider_headers.items()}

                r = requests.get(url, timeout=10, headers=provider_headers if provider_headers else None)
                if r.status_code == 200:
                    data = r.json()
                    # try multiple shapes
                    val = None
                    if isinstance(data, dict):
                        if 'rates' in data and isinstance(data.get('rates'), dict):
                            val = data['rates'].get('INR')
                        elif 'usd' in data and isinstance(data.get('usd'), dict):
                            val = data['usd'].get('inr')
                        elif 'INR' in data:
                            val = data.get('INR')
                        # apyhub-style response might be {'data': {'INR': ...}} or {'result': ...}
                        elif 'data' in data and isinstance(data.get('data'), dict):
                            # try common nested shapes
                            if 'INR' in data['data']:
                                val = data['data'].get('INR')
                            elif 'rates' in data['data'] and 'INR' in data['data']['rates']:
                                val = data['data']['rates'].get('INR')
                    if val:
                        sources[f'provider:{provider_url}'] = float(val)
            except Exception:
                frappe.log_error("Configured exchange provider request failed", traceback.format_exc())
    except Exception:
        pass

    # 2b) Preferred public provider: exchangerate.host (use only if it returns authoritative data or an API key is configured)
    try:
        # Allow admins to provide exchangerate.host API key via site config
        ex_key = conf.get('exchangerate_host_api_key') or conf.get('exchange_provider_api_key')
        # If a site-config provider is not configured, we may try exchangerate.host, but only accept it when
        # the response marks success=True or when an API key is provided and returns valid rates.
        if not (conf.get("exchange_provider_url") or conf.get("preferred_exchange_provider_url")):
            url = "https://api.exchangerate.host/latest?base=USD"
            if ex_key:
                url = f"{url}&access_key={ex_key}"
            r = requests.get(url, timeout=8)
            if r.status_code == 200:
                data = r.json()
                if data.get('success') is False and not ex_key:
                    frappe.log('exchangerate.host skipped: missing access key')
                else:
                    rates = data.get('rates', {})
                    if rates and isinstance(rates, dict):
                        # Convert keys to uppercase and ensure numeric values
                        normalized = {k.upper(): float(v) for k, v in rates.items() if isinstance(v, (int, float, str))}
                        normalized['USD'] = 1.0
                        return {
                            'rates': normalized,
                            'last_updated': data.get('date', ''),
                            'source': 'exchangerate.host',
                            'sources': {'exchangerate.host': normalized}
                        }
    except Exception:
        # Do not fail; fall back to aggregation
        frappe.log_error('exchangerate.host primary fetch failed', traceback.format_exc())

    # 3) Public providers — collect full rates dicts when possible
    provider_rates = {}

    try:
        # fawazahmed0 (USD base)
        api_url = "https://cdn.jsdelivr.net/npm/@fawazahmed0/currency-api@latest/v1/currencies/usd.json"
        r = requests.get(api_url, timeout=10)
        if r.status_code == 200:
            data = r.json()
            usd_map = data.get('usd', {})
            if isinstance(usd_map, dict):
                normalized = {k.upper(): float(v) for k, v in usd_map.items() if isinstance(v, (int, float, str))}
                normalized['USD'] = 1.0
                provider_rates['fawazahmed0'] = normalized
    except Exception:
        frappe.log_error("Fawazahmed0 fetch failed", traceback.format_exc())

    try:
        # open.er-api
        api_url = "https://open.er-api.com/v6/latest/USD"
        r = requests.get(api_url, timeout=10)
        if r.status_code == 200:
            data = r.json()
            rates = data.get('rates', {})
            if isinstance(rates, dict):
                normalized = {k.upper(): float(v) for k, v in rates.items() if isinstance(v, (int, float, str))}
                normalized['USD'] = 1.0
                provider_rates['open.er-api'] = normalized
    except Exception:
        frappe.log_error("open.er-api fetch failed", traceback.format_exc())

    try:
        # exchangerate-api
        api_url = "https://api.exchangerate-api.com/v4/latest/USD"
        r = requests.get(api_url, timeout=10)
        if r.status_code == 200:
            data = r.json()
            rates = data.get('rates', {})
            if isinstance(rates, dict):
                normalized = {k.upper(): float(v) for k, v in rates.items() if isinstance(v, (int, float, str))}
                normalized['USD'] = 1.0
                provider_rates['exchangerate-api'] = normalized
    except Exception:
        frappe.log_error("exchangerate-api fetch failed", traceback.format_exc())

    try:
        # frankfurter (USD base when not specifying 'to')
        api_url = "https://api.frankfurter.app/latest?from=USD"
        r = requests.get(api_url, timeout=10)
        if r.status_code == 200:
            data = r.json()
            rates = data.get('rates', {})
            if isinstance(rates, dict):
                normalized = {k.upper(): float(v) for k, v in rates.items() if isinstance(v, (int, float, str))}
                normalized['USD'] = 1.0
                provider_rates['frankfurter'] = normalized
    except Exception:
        frappe.log_error("frankfurter fetch failed", traceback.format_exc())

    try:
        # floatrates (USD base)
        api_url = "https://www.floatrates.com/daily/usd.json"
        r = requests.get(api_url, timeout=10)
        if r.status_code == 200:
            data = r.json()
            normalized = {}
            for k, v in (data or {}).items():
                try:
                    code = k.upper()
                    rate = float(v.get('rate'))
                    normalized[code] = rate
                except Exception:
                    pass
            if normalized:
                normalized['USD'] = 1.0
                provider_rates['floatrates'] = normalized
    except Exception:
        frappe.log_error("floatrates fetch failed", traceback.format_exc())

    try:
        # exchangerate.host full rates
        api_url = "https://api.exchangerate.host/latest?base=USD"
        r = requests.get(api_url, timeout=10)
        if r.status_code == 200:
            data = r.json()
            rates = data.get('rates', {})
            if isinstance(rates, dict) and rates:
                normalized = {k.upper(): float(v) for k, v in rates.items() if isinstance(v, (int, float, str))}
                normalized['USD'] = 1.0
                provider_rates['exchangerate.host'] = normalized
    except Exception:
        # access key error or failure
        pass

    # If we collected provider_rates for many currencies, aggregate per-currency
    if provider_rates:
        all_currencies = set()
        for rates in provider_rates.values():
            all_currencies.update(rates.keys())

        # Build consensus per currency
        final_rates = {'USD': 1.0}
        for cur in sorted(all_currencies):
            if cur == 'USD':
                continue
            vals = []
            for p, rates in provider_rates.items():
                if cur in rates:
                    vals.append(float(rates[cur]))
            if not vals:
                continue
            vals_sorted = sorted(vals)
            n = len(vals_sorted)
            if n >= 4:
                trimmed = vals_sorted[1:-1]
                consensus = sum(trimmed) / len(trimmed)
            else:
                if n % 2 == 1:
                    consensus = vals_sorted[n // 2]
                else:
                    consensus = (vals_sorted[n // 2 - 1] + vals_sorted[n // 2]) / 2.0
            final_rates[cur] = consensus

        last_updated = ";".join([f"{k}:providers={len(v)}" for k, v in provider_rates.items()])
        return {
            'rates': final_rates,
            'last_updated': last_updated,
            'source': 'aggregated',
            'sources': {k: v for k, v in provider_rates.items()}
        }


    # 4) Optional: Google Finance scrape (disabled by default — enable via site config key `use_google_finance`)
    try:
        conf = frappe.get_conf() or {}
        if conf.get('use_google_finance'):
            try:
                r = requests.get('https://www.google.com/finance/quote/USD-INR', timeout=10)
                if r.status_code == 200:
                    text = r.text
                    import re
                    m = re.search(r'YMlKec[^>]*>([0-9]+\.[0-9]+)<', text)
                    if m:
                        sources['google_finance'] = float(m.group(1))
            except Exception:
                frappe.log_error('Google Finance scrape failed', traceback.format_exc())
    except Exception:
        pass

    # If we collected rates from multiple sources, compute a robust consensus
    if sources:
        # Respect admin preferred provider if configured in site config
        try:
            conf = frappe.get_conf() or {}
            preferred = conf.get("preferred_exchange_provider")
            if preferred:
                # Exact key match (e.g., 'frankfurter', 'exchangerate.host', 'erpnext')
                if preferred in sources:
                    val = sources[preferred]
                    return {
                        'rates': {'USD': 1.0, 'INR': float(val)},
                        'last_updated': f"preferred:{preferred}",
                        'source': preferred,
                        'sources': sources
                    }
                # Partial match (allow values like 'frankfurter.app' or 'frankfurter')
                for k, v in sources.items():
                    if preferred in k:
                        return {
                            'rates': {'USD': 1.0, 'INR': float(v)},
                            'last_updated': f"preferred:{k}",
                            'source': k,
                            'sources': sources
                        }
        except Exception:
            # If preferred provider lookup fails, continue to aggregation
            pass

        vals = list(sources.values())
        vals_sorted = sorted(vals)
        n = len(vals_sorted)

        # If there are >=4 sources, compute trimmed mean (drop min and max) for stability
        if n >= 4:
            trimmed = vals_sorted[1:-1]
            consensus = sum(trimmed) / len(trimmed)
        else:
            # Fallback to median for smaller sample sizes
            if n % 2 == 1:
                consensus = vals_sorted[n // 2]
            else:
                consensus = (vals_sorted[n // 2 - 1] + vals_sorted[n // 2]) / 2.0

        # Build rates dict (USD base) and include INR consensus
        rates = {'USD': 1.0, 'INR': consensus}
        last_updated = ";".join([f"{k}:{v}" for k, v in sources.items()])
        return {
            'rates': rates,
            'last_updated': last_updated,
            'source': 'aggregated',
            'sources': sources
        }

    # If nothing worked, return None
    return None


@frappe.whitelist()
def get_exchange_rates(force_refresh=False):
    """
    Get exchange rates - tries cache first, then live API, then fallback
    """
    # Convert string to boolean (from JS)
    if isinstance(force_refresh, str):
        force_refresh = force_refresh.lower() in ('true', '1', 'yes')

    # Check cache first (unless force refresh)
    if not force_refresh:
        cached = get_cached_rates()
        if cached:
            return {
                "rates": cached.get("rates", {}),
                "names": CURRENCY_NAMES,
                "base": "USD",
                "last_updated": cached.get("last_updated", "Cached"),
                "source": cached.get("source", "cache")
            }

    # Try to fetch live rates
    live_data = fetch_live_rates()

    if live_data:
        set_cached_rates(live_data)
        return {
            "rates": live_data["rates"],
            "names": CURRENCY_NAMES,
            "base": "USD",
            "last_updated": live_data["last_updated"],
            "source": live_data.get("source", "live")
        }

    # Fallback to static rates
    return {
        "rates": FALLBACK_RATES,
        "names": CURRENCY_NAMES,
        "base": "USD",
        "last_updated": "Fallback (API unavailable)",
        "source": "fallback"
    }


def convert_currency(amount, from_currency, to_currency):
    """
    Convert amount from one currency to another (internal function)
    Returns converted amount or None if conversion fails
    """
    try:
        # Get rates from cache or fetch
        rates = {}
        cached = get_cached_rates()
        if cached:
            rates = cached.get("rates", {})

        if not rates:
            live_data = fetch_live_rates()
            if live_data:
                set_cached_rates(live_data)
                rates = live_data.get("rates", {})

        if not rates:
            rates = FALLBACK_RATES

        amount = float(amount)

        if from_currency not in rates or to_currency not in rates:
            return None

        # Convert to USD first, then to target currency
        usd_amount = amount / rates[from_currency]
        return usd_amount * rates[to_currency]
    except Exception:
        return None


@frappe.whitelist()
def search_currencies(query=""):
    """
    Search currencies by code or name for autocomplete
    """
    query = (query or "").strip().upper()
    results = []

    rates_data = get_exchange_rates()
    available_currencies = set(rates_data.get("rates", {}).keys())

    # Popular currencies to show first
    popular = ['USD', 'EUR', 'GBP', 'INR', 'AED', 'SAR', 'JPY', 'CNY', 'AUD', 'CAD', 'CHF', 'SGD']

    if not query:
        # Return popular currencies first, then rest alphabetically
        for code in popular:
            if code in available_currencies:
                name = CURRENCY_NAMES.get(code, code)
                results.append({"code": code, "name": name, "label": f"{code} - {name}"})

        for code in sorted(available_currencies):
            if code not in popular:
                name = CURRENCY_NAMES.get(code, code)
                results.append({"code": code, "name": name, "label": f"{code} - {name}"})
    else:
        for code in sorted(available_currencies):
            name = CURRENCY_NAMES.get(code, code)
            if query in code or query in name.upper():
                results.append({"code": code, "name": name, "label": f"{code} - {name}"})

    return results[:50]