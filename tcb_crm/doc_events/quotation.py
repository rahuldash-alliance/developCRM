from erpnext.accounts.doctype.journal_entry.journal_entry import get_exchange_rate
import frappe
from frappe import _
from frappe.model.mapper import get_mapped_doc
from frappe.utils import flt
from tcb_crm.tcb_crm.utils.currency import convert_currency
import json
import traceback

@frappe.whitelist()
def make_quotation(source_name, target_doc=None):
    def set_missing_values(source, target):

        quotation = frappe.get_doc(target)

        company_currency = frappe.get_cached_value(
            "Company", quotation.company, "default_currency"
        )

        if company_currency == quotation.currency:
            exchange_rate = 1
        else:
            exchange_rate = get_exchange_rate(
                quotation.currency,
                company_currency,
                quotation.transaction_date,
                args="for_selling",
            )

        quotation.conversion_rate = exchange_rate

        quotation.run_method("set_missing_values")

        if not source.get("items", []):
            quotation.opportunity = source.name

        quotation.quotation_to = "Opportunity"
        quotation.party_name = source.name

    doclist = get_mapped_doc(
        "Opportunity",
        source_name,
        {
            "Opportunity": {
                "doctype": "Quotation",
                "field_map": {"opportunity_from": "quotation_to", "name": "enq_no"},
            },
            "Opportunity Item": {
                "doctype": "Quotation Item",
                "field_map": {
                    "parent": "prevdoc_docname",
                    "parenttype": "prevdoc_doctype",
                    "uom": "stock_uom",
                },
                "add_if_empty": True,
            },
        },
        target_doc,
        set_missing_values,
    )

    return doclist


def default_conversion_rates():
    return {
        "conversion_type": 0.0,
        "rate_70_plus": 0.0,
        "rate_41_69": 0.0,
        "rate_up_to_40": 0.0,
        "transparent_fabric": 0.0,
        "uv_rate": 0.0,
        "palletization_rate": 0.0,
        "back_seam_rate": 0.0,
        "griptech_rate": 0.0,
        "printing_small_batch_rate": 0.0,
        "extended_valve_rate": 0.0,
        "pocket_valve_rate": 0.0,
        "bopp_rate": 0.0,
        "two_layer_rate": 0.0,
    }


def map_inr_conversion_rates(cm):
    return {
        "conversion_type": 1.0,
        "rate_70_plus": float(cm.get("plain_bag_white_weight_great_70_grms_inr") or 0),
        "rate_41_69": float(cm.get("plain_bag_white_weight_41_to_69_inr") or 0),
        "rate_up_to_40": float(cm.get("for_small_bags_up_to_40_grms_inr") or 0),
        "transparent_fabric": float(cm.get("for_transparent_fabricinr") or 0),
        "uv_rate": float(cm.get("for_uv_inr") or 0),
        "palletization_rate": float(cm.get("for_palletization_inr") or 0),
        "back_seam_rate": float(cm.get("for_back_seam_bags_inr") or 0),
        "griptech_rate": float(cm.get("for_griptech_bags_inr") or 0),
        "printing_small_batch_rate": float(
            cm.get("for_printing_below_50000_bags_inr") or 0
        ),
        "extended_valve_rate": float(cm.get("for_extended_valve_inr") or 0),
        "pocket_valve_rate": float(cm.get("for_pocket_valve_inr") or 0),
        "bopp_rate": float(cm.get("for_bopp_bags_inr") or 0),
        "two_layer_rate": float(cm.get("for_2_layer_bags_inr") or 0),
    }


def map_usd_conversion_rates(cm):
    return {
        "conversion_type": 2.0,
        "rate_70_plus": float(cm.get("plain_bag_white_weight_great_70_grms_usd") or 0),
        "rate_41_69": float(cm.get("plain_bag_white_weight_41_to_69_usd") or 0),
        "rate_up_to_40": float(cm.get("for_small_bags_up_to_40_grms_usd") or 0),
        "transparent_fabric": float(cm.get("for_transparent_fabricusd") or 0),
        "uv_rate": float(cm.get("for_uv_usd") or 0),
        "palletization_rate": float(cm.get("for_palletization_usd") or 0),
        "back_seam_rate": float(cm.get("for_back_seam_bags_usd") or 0),
        "griptech_rate": float(cm.get("for_griptech_bags_usd") or 0),
        "printing_small_batch_rate": float(
            cm.get("for_printing_below_50000_bags_usd") or 0
        ),
        "extended_valve_rate": float(cm.get("for_extended_valve_usd") or 0),
        "pocket_valve_rate": float(cm.get("for_pocket_valve_usd") or 0),
        "bopp_rate": float(cm.get("for_bopp_bags_usd") or 0),
        "two_layer_rate": float(cm.get("for_2_layer_bags_usd") or 0),
    }


def map_us_customer_conversion_rates(cm):
    return {
        "conversion_type": 3.0,
        "rate_70_plus": float(cm.get("white_weight_plain_great_70_grms_usd") or 0),
        "rate_41_69": float(cm.get("white_bag_plain_weight_41_to_69_usd") or 0),
        "rate_up_to_40": float(cm.get("small_bags_up_to_40_grms_usd") or 0),
        "transparent_fabric": float(cm.get("transparent_fabricusd") or 0),
        "uv_rate": float(cm.get("uv_usd") or 0),
        "palletization_rate": float(cm.get("palletization_usd") or 0),
        "back_seam_rate": float(cm.get("back_seam_bags_usd") or 0),
        "griptech_rate": float(cm.get("griptech_bags_usd") or 0),
        "printing_small_batch_rate": float(
            cm.get("printing_below_50000_bags_usd") or 0
        ),
        "extended_valve_rate": float(cm.get("extended_valve_usd") or 0),
        "pocket_valve_rate": float(cm.get("pocket_valve_usd") or 0),
        "bopp_rate": float(cm.get("bopp_bags_usd") or 0),
        "two_layer_rate": float(cm.get("2_layer_bags_usd") or 0),
    }


def get_conversion_rates_by_location(manufacturing_at, customer_country):
    fields_config = {
        "inr": [
            "plain_bag_white_weight_great_70_grms_inr",
            "plain_bag_white_weight_41_to_69_inr",
            "for_small_bags_up_to_40_grms_inr",
            "for_transparent_fabricinr",
            "for_uv_inr",
            "for_palletization_inr",
            "for_back_seam_bags_inr",
            "for_griptech_bags_inr",
            "for_printing_below_50000_bags_inr",
            "for_extended_valve_inr",
            "for_pocket_valve_inr",
            "for_bopp_bags_inr",
            "for_2_layer_bags_inr",
        ],
        "usd_std": [
            "plain_bag_white_weight_great_70_grms_usd",
            "plain_bag_white_weight_41_to_69_usd",
            "for_small_bags_up_to_40_grms_usd",
            "for_transparent_fabricusd",
            "for_uv_usd",
            "for_palletization_usd",
            "for_back_seam_bags_usd",
            "for_griptech_bags_usd",
            "for_printing_below_50000_bags_usd",
            "for_extended_valve_usd",
            "for_pocket_valve_usd",
            "for_bopp_bags_usd",
            "for_2_layer_bags_usd",
        ],
        "usd_us": [
            "white_weight_plain_great_70_grms_usd",
            "white_bag_plain_weight_41_to_69_usd",
            "small_bags_up_to_40_grms_usd",
            "transparent_fabricusd",
            "uv_usd",
            "palletization_usd",
            "back_seam_bags_usd",
            "griptech_bags_usd",
            "printing_below_50000_bags_usd",
            "extended_valve_usd",
            "pocket_valve_usd",
            "bopp_bags_usd",
            "2_layer_bags_usd",
        ],
    }

    try:
        manufacturing_at = (manufacturing_at or "").strip().lower()

        if manufacturing_at == "india" and customer_country == "India":
            fields, mapper = fields_config["inr"], map_inr_conversion_rates
        elif manufacturing_at == "india":
            fields, mapper = fields_config["usd_std"], map_usd_conversion_rates
        elif manufacturing_at == "usa":
            fields, mapper = fields_config["usd_us"], map_us_customer_conversion_rates
        else:
            return default_conversion_rates()

        cm_list = frappe.get_list(
            "Conversion Master",
            filters={},
            fields=fields,
            order_by="date desc",
            limit_page_length=1,
        )

        return mapper(cm_list[0]) if cm_list else default_conversion_rates()
    except Exception:
        frappe.log_error(
            "Error in get_conversion_rates_by_location", traceback.format_exc()
        )
        return default_conversion_rates()



def get_freight_charges_breakdown(doc, item, shipping_country):
    """
    CORRECTED with actual Freight Master field names
    Formula: freight_per_bag = (freight_inr / exchange_rate) / (bags_per_pallet × pallets_per_container)
    """
    import traceback

    freight_details = {
        'incoterm': doc.get('incoterm', 'Not Set'),
        'port_of_loading': doc.get('custom_port_of_loading', 'Not Set'),
        'delivery_port': doc.get('custom_delivery_port', 'Not Set'),
        'container_size': doc.get('custom_container_size', 'Not Set'),
        'freight_charge': 0,
        'breakdown_html': '',
        'breakdown_list': []
    }

    freight_breakdown = []
    freight_charge_per_unit = 0

    try:
        incoterm = (doc.get('incoterm') or '').strip().upper()

        # Only EXW has no freight
        freight_excluded = ['EXW']

        exchange_rate = flt(doc.get('custom_exchange_price_for_rm_value', 89.77))
        bags_per_pallet = flt(item.get('custom_bags_per_pallet__bale', 0))
        pallets_per_container = flt(item.get('custom_bale__pallet_per_container__truck', 0))

        if incoterm in freight_excluded:
            freight_breakdown.append(f"<b>Incoterm: {incoterm}</b> (No Freight)")
            freight_breakdown.append("Buyer picks up from factory")
            freight_charge_per_unit = 0

        else:
            # All other incoterms calculate freight
            freight_breakdown.append(f"<b>Incoterm: {incoterm}</b> (Freight Included)")

            port_loading = doc.get('custom_port_of_loading')  # Destination (for FOB)
            port_delivery = doc.get('custom_delivery_port')   # Port (for CIF/CFR)
            container_size = doc.get('custom_container_size')

            # Determine delivery type based on shipping country and incoterm
            shipping_address = frappe.get_doc('Address', doc.get('shipping_address_name')) if doc.get('shipping_address_name') else None
            shipping_country_name = shipping_address.country if shipping_address else ''

            # Build query based on incoterm and available data
            freight_filters = {}
            freight_rate = 0
            freight_currency = 'USD'

            try:
                if incoterm in ['FOB', 'FCA', 'FAS', 'FOR'] and port_loading:
                    # Domestic freight to port of loading
                    # Match with destination field in Freight Master
                    freight_filters = {
                        'destination': port_loading,
                        'delivery_type': 'India Domestic'
                    }

                    freight_list = frappe.get_list('Freight Master', 
                        filters=freight_filters,
                        fields=['name', 'destination', 'inr_per_truck', 'currency', 'delivery_type'],
                        limit_page_length=1)

                    if freight_list:
                        freight_data = freight_list[0]
                        freight_rate = flt(freight_data.get('inr_per_truck', 0))
                        freight_currency = 'INR'

                        freight_breakdown.append(f"<b>Destination:</b> {port_loading}")
                        freight_breakdown.append(f"<b>Type:</b> India Domestic")
                        freight_breakdown.append(f"<b>Rate:</b> ₹{freight_rate:,.2f} per truck")

                elif incoterm in ['CIF', 'CFR', 'CPT', 'CIP'] and port_delivery and container_size:
                    # International freight to delivery port
                    # Match with port_name field in Freight Master
                    freight_filters = {
                        'port_name': port_delivery,
                        'container_size': container_size,
                        'delivery_type': 'India International'
                    }

                    freight_list = frappe.get_list('Freight Master',
                        filters=freight_filters,
                        fields=['name', 'port_name', 'container_size', 'container_price', 'currency', 'delivery_type'],
                        limit_page_length=1)

                    if freight_list:
                        freight_data = freight_list[0]
                        freight_rate = flt(freight_data.get('container_price', 0))
                        freight_currency = freight_data.get('currency', 'USD')

                        freight_breakdown.append(f"<b>Delivery Port:</b> {port_delivery}")
                        freight_breakdown.append(f"<b>Container:</b> {container_size}")
                        freight_breakdown.append(f"<b>Rate:</b> ${freight_rate:,.2f} per container")

                # Calculate per bag using YOUR formula
                if freight_rate > 0:
                    if bags_per_pallet > 0 and pallets_per_container > 0:
                        total_bags_capacity = bags_per_pallet * pallets_per_container
                        freight_breakdown.append(f"<b>Capacity:</b> {bags_per_pallet:,.0f} bags/pallet × {pallets_per_container:,.0f} pallets")
                        freight_breakdown.append(f"<b>Total:</b> {total_bags_capacity:,.0f} bags per container/truck")

                        if freight_currency == 'INR':
                            freight_usd = freight_rate / exchange_rate
                            freight_breakdown.append(f"<b>Convert:</b> ₹{freight_rate:,.2f} ÷ {exchange_rate:.2f} = ${freight_usd:,.6f}")
                        else:
                            freight_usd = freight_rate

                        freight_charge_per_unit = freight_usd / total_bags_capacity
                        freight_breakdown.append(f"<b>Per Bag:</b> ${freight_usd:,.6f} ÷ {total_bags_capacity:,.0f} = ${freight_charge_per_unit:.10f}")
                    else:
                        # Fallback
                        qty = flt(item.get('qty', 0))
                        if qty > 0:
                            freight_breakdown.append("<b>Note:</b> Pallet fields not set, using quantity")
                            freight_usd = freight_rate / exchange_rate if freight_currency == 'INR' else freight_rate
                            freight_charge_per_unit = freight_usd / qty
                            freight_breakdown.append(f"<b>Per Bag:</b> ${freight_usd:,.6f} ÷ {qty:,.0f} = ${freight_charge_per_unit:.10f}")
                else:
                    freight_breakdown.append("<b>No freight rate found in Freight Master</b>")
                    if port_loading:
                        freight_breakdown.append(f"Port/Destination: {port_loading}")
                    if port_delivery:
                        freight_breakdown.append(f"Delivery Port: {port_delivery}")
                    freight_breakdown.append("Please add entry to Freight Master")

            except Exception as e:
                frappe.log_error(f"Freight query error: {str(e)}\n{traceback.format_exc()}", 'Freight Master Query')
                freight_breakdown.append(f"<b>Error:</b> {str(e)}")

    except Exception as e:
        frappe.log_error(f"Freight breakdown error: {str(e)}\n{traceback.format_exc()}", 'Freight Breakdown')
        freight_breakdown.append(f"<b>Error:</b> {str(e)}")

    breakdown_html = ''
    for line in freight_breakdown:
        if line:
            breakdown_html += f'<li style="margin:3px 0;font-size:11px;">{line}</li>'

    freight_details['freight_charge'] = freight_charge_per_unit
    freight_details['breakdown_html'] = breakdown_html
    freight_details['breakdown_list'] = freight_breakdown

    return freight_details


def get_rm_rate(
    doc, prev_rm_type=None, preserve_exchange_rate=False, prefer_cached_rates=False
):

    rm_type_field_map = {
        "Domestic": "domestic_rs",
        "Deemed": "deemed_rs",
        "Import USD": "import_usd",
    }

    rm_type = (
        doc.get("custom_rm_type")
        if isinstance(doc, dict)
        else getattr(doc, "custom_rm_type", None)
    )
    if rm_type not in rm_type_field_map:
        return 0, "1.00", None

    rm_list = frappe.get_list(
        "RM Master",
        filters={"rm_type": "PP"},
        fields=[rm_type_field_map[rm_type]],
        order_by="date desc",
        limit_page_length=1,
    )
    if not rm_list:
        return 0, 1, None

    rm_data = rm_list[0]
    rm_value = flt(rm_data.get(rm_type_field_map[rm_type]) or 0)

    if isinstance(doc, dict):
        current_rm_value = doc.get("custom_rm_value")
    else:
        current_rm_value = getattr(doc, "custom_rm_value", None)

    if not current_rm_value or (prev_rm_type and prev_rm_type != rm_type):
        if isinstance(doc, dict):
            doc["custom_rm_value"] = rm_value
        else:
            doc.custom_rm_value = rm_value
    else:
        rm_value = flt(current_rm_value)

    if isinstance(doc, dict):
        shipping_address = (
            frappe.get_doc("Address", doc.get("shipping_address_name"))
            if doc.get("shipping_address_name")
            else None
        )
    else:
        shipping_address = (
            frappe.get_doc("Address", doc.shipping_address_name)
            if getattr(doc, "shipping_address_name", None)
            else None
        )
    shipping_country = shipping_address.country if shipping_address else ""

    # Base outputs
    display_usd_rate = 1.0
    rm_rate_per_gram = 0
    provider_source = None

    existing_display_value = None
    existing_provider = None
    if preserve_exchange_rate:
        try:
            if isinstance(doc, dict):
                existing_display_value = doc.get("custom_exchange_price_for_rm_value")
                existing_provider = doc.get("custom_exchange_rate_provider")
            else:
                existing_display_value = getattr(
                    doc, "custom_exchange_price_for_rm_value", None
                )
                existing_provider = getattr(doc, "custom_exchange_rate_provider", None)

            if existing_display_value in (None, "", 0, "0", 1, "1"):
                existing_display_value = None
            else:
                try:
                    existing_display_value = float(existing_display_value)
                except Exception:
                    existing_display_value = None
        except Exception:
            existing_display_value = None

    def fetch_usd_inr_rate():
        provider_rates = {}

        # 1) ERPNext exchange settings
        # try:
        #     from erpnext.setup.utils import get_exchange_rate as erp_get
        #     from frappe.utils import today as _today

        #     erp_rate = erp_get("USD", "INR", _today())
        #     if erp_rate and float(erp_rate) > 1:
        #         frappe.log(
        #             f"Fetched USD→INR from ERPNext Currency Exchange Settings: {erp_rate}"
        #         )
        #         return float(erp_rate), "erpnext"
        # except Exception:
        #     frappe.log_error(
        #         "Unable to fetch USD→INR from ERPNext Currency Exchange Settings",
        #         traceback.format_exc(),
        #     )

        # 2) Public provider
        # try:
        #     import requests

        #     api_url = "https://www.floatrates.com/daily/usd.json"
        #     resp = requests.get(api_url, timeout=6)
        #     if resp.status_code == 200:
        #         data = resp.json()
        #         rate = 0
        #         # if rate:
        #         #     frappe.log(f"Fetched USD→INR from exchangerate.host: {rate}")
        #         #     return float(rate), "exchangerate.host"
        #         normalized = {}
        #         for k, v in (data or {}).items():
        #             try:
        #                 code = k.upper()
        #                 rate = float(v.get('rate'))
        #                 normalized[code] = rate
        #             except Exception:
        #                 pass
        #             if rate:
        #                 return float(rate),"floatrates.com"
        #     if normalized:
        #         normalized['USD'] = 1.0
        #         provider_rates['floatrates'] = normalized
        # except Exception:
        #     frappe.log_error(
        #         "Unable to fetch USD→INR from floatrates.com.com",
        #         traceback.format_exc(),
        #     )

        # 3) Cached aggregated rates
        try:
            from tcb_crm.utils.currency import get_exchange_rates

            rates_data = get_exchange_rates(force_refresh=not prefer_cached_rates)
            rates = rates_data.get("rates", {}) if isinstance(rates_data, dict) else {}
            inr_rate = rates.get("INR")
            if inr_rate:
                provider = (
                    rates_data.get("source") if isinstance(rates_data, dict) else None
                )
                if provider == "aggregated" and isinstance(
                    rates_data.get("sources"), dict
                ):
                    contrib = ",".join(sorted(rates_data.get("sources").keys()))
                    provider = f"aggregated:{contrib}"
                frappe.log(
                    f"Fetched USD→INR from get_exchange_rates: {inr_rate} (source={provider})"
                )
                return float(inr_rate), provider
        except Exception:
            frappe.log_error(
                "Unable to fetch USD→INR from get_exchange_rates",
                traceback.format_exc(),
            )

        # 4) Final fallback
        try:
            val = convert_currency(1, "USD", "INR")
            if val is not None:
                frappe.log(f"Fetched USD→INR from convert_currency: {val}")
                return float(val), "fallback"
            return None, None
        except Exception:
            frappe.log_error(
                "Final fallback convert_currency failed for USD→INR",
                traceback.format_exc(),
            )
            return None, None

    if shipping_country == "India":
        if rm_type in ["Domestic", "Deemed"]:
            # RM value is already INR per MT
            rm_rate_per_gram = flt(rm_value) / 1_000_000
            usd_res = fetch_usd_inr_rate()
            usd_inr = usd_res[0] if usd_res and usd_res[0] is not None else None
            provider = usd_res[1] if usd_res and len(usd_res) > 1 else None

            if usd_inr is not None:
                display_usd_rate = usd_inr
                provider_source = provider
            else:
                display_usd_rate = convert_currency(1, "USD", "INR")
        elif rm_type == "Import USD":
            # RM in USD per MT; convert USD→INR for internal cost
            usd_res = fetch_usd_inr_rate()
            usd_to_inr = (
                usd_res[0] if usd_res and usd_res[0] is not None else None
            ) or convert_currency(1, "USD", "INR")
            provider = usd_res[1] if usd_res and len(usd_res) > 1 else None
            rm_value_inr = rm_value * usd_to_inr
            rm_rate_per_gram = rm_value_inr / 1_000_000

            if usd_res and usd_res[0] is not None:
                display_usd_rate = float(usd_res[0])
                provider_source = provider
            else:
                display_usd_rate = convert_currency(1, "USD", "INR")
                provider_source = provider
        else:
            rm_rate_per_gram = 0
            display_usd_rate = 1.0

    else:
        if rm_type in ["Domestic", "Deemed"]:
            # INR RM → convert to USD
            custom_exchange_val = None
            try:
                if isinstance(doc, dict):
                    custom_exchange_val = doc.get("custom_exchange_price_for_rm_value")
                else:
                    custom_exchange_val = getattr(
                        doc, "custom_exchange_price_for_rm_value", None
                    )

                if custom_exchange_val in (None, "", 0, "0"):
                    custom_exchange_val = None
                else:
                    custom_exchange_val = float(custom_exchange_val)
            except Exception:
                custom_exchange_val = None

            usd_res = None
            try:
                usd_res = fetch_usd_inr_rate()
            except Exception:
                usd_res = None

            usd_inr = usd_res[0] if usd_res and usd_res[0] is not None else None
            provider = usd_res[1] if usd_res and len(usd_res) > 1 else None

            if custom_exchange_val:
                try:
                    inr_to_usd = 1.0 / float(custom_exchange_val)
                    rm_value_usd = rm_value * inr_to_usd
                    rm_rate_per_gram = rm_value_usd / 1_000_000
                    display_usd_rate = float(custom_exchange_val)
                    provider_source = "manual"
                except Exception:
                    custom_exchange_val = None

            if not custom_exchange_val:
                inr_to_usd = None
                if usd_inr is not None:
                    try:
                        inr_to_usd = 1.0 / float(usd_inr)
                    except Exception:
                        inr_to_usd = None
                if inr_to_usd is None:
                    inr_to_usd = convert_currency(1, "INR", "USD")

                if inr_to_usd is not None:
                    rm_value_usd = rm_value * inr_to_usd
                    rm_rate_per_gram = rm_value_usd / 1_000_000
                else:
                    rm_rate_per_gram = 0

                if usd_inr is not None:
                    display_usd_rate = float(usd_inr)
                    provider_source = provider
                else:
                    usd_inr_alt = convert_currency(1, "USD", "INR")
                    if usd_inr_alt is not None:
                        display_usd_rate = float(usd_inr_alt)

        elif rm_type == "Import USD":
            rm_rate_per_gram = rm_value / 1_000_000
            usd_res = fetch_usd_inr_rate()
            usd_inr = (
                usd_res[0]
                if usd_res and usd_res[0] is not None
                else convert_currency(1, "USD", "INR")
            )
            provider = usd_res[1] if usd_res and len(usd_res) > 1 else None
            display_usd_rate = float(usd_inr) if usd_inr is not None else 1.0
            provider_source = provider
        else:
            rm_rate_per_gram = 0
            display_usd_rate = 1.0

    # Preserve requested display rate if valid
    if preserve_exchange_rate and existing_display_value is not None:
        try:
            display_usd_rate = round(float(existing_display_value), 2)
            provider_source = existing_provider
        except Exception:
            pass

    # Normalize display to 2 decimals
    try:
        display_usd_rate = round(float(display_usd_rate), 2)
    except Exception:
        display_usd_rate = float(display_usd_rate or 1.0)

    formatted_display_rate = f"{display_usd_rate:.2f}"

    return rm_rate_per_gram, formatted_display_rate, provider_source


def calculate_bag_rate(row, conversion_rate, debug=False):
    try:
        total_weight = float(row.get("considered_bag_weight") or 0)
    except (ValueError, TypeError):
        return 0.0, ["Invalid weight value"]

    if total_weight <= 0:
        return 0.0, ["Weight must be greater than 0"]

    conversion_type = conversion_rate.get("conversion_type")
    currency_symbol = "₹" if conversion_type == 1.0 else "$"

    charge_descriptions = []

    # Base rate by weight tier
    if total_weight >= 70.0:
        conv_rate_per_gram = conversion_rate.get("rate_70_plus", 0)
        tier = "≥70g"
    elif 41.0 <= total_weight <= 69.0:
        conv_rate_per_gram = conversion_rate.get("rate_41_69", 0)
        tier = "41-69g"
    else:
        conv_rate_per_gram = conversion_rate.get("rate_up_to_40", 0)
        tier = "≤40g"

    if debug:
        charge_descriptions.append(
            f"Base ({tier}): {currency_symbol}{conv_rate_per_gram:.6f}"
        )

    # Feature-based add-ons
    features = [
        (
            "colour_of_base_fabric",
            "Transparent",
            "transparent_fabric",
            "Transparent Fabric",
        ),
        ("uv_s", "Yes", "uv_rate", "UV Protection"),
        ("bag_type", "Back Seam", "back_seam_rate", "Back Seam"),
        ("griptech", "Yes", "griptech_rate", "GripTech"),
        ("valve_type", "Extended", "extended_valve_rate", "Extended Valve"),
        ("valve_type", "Pocket", "pocket_valve_rate", "Pocket Valve"),
        ("bag_material", "BOPP", "bopp_rate", "BOPP Material"),
    ]

    feature_cost_per_gram = 0.0
    for field, value, rate_key, desc in features:
        if row.get(field) == value:
            feature_rate = conversion_rate.get(rate_key, 0)
            feature_cost_per_gram += feature_rate
            if debug:
                charge_descriptions.append(
                    f"{desc}: {currency_symbol}{feature_rate:.3f}"
                )

    # Multi-layer add-on
    if float(row.get("number_of_ply") or 1) >= 2:
        rate = conversion_rate.get("two_layer_rate", 0)
        feature_cost_per_gram += rate
        if debug:
            charge_descriptions.append(f"Multi-Layer: {currency_symbol}{rate:.3f}")

    # Palletization add-on
    if row.get("packing") == "Pallet":
        rate = conversion_rate.get("palletization_rate", 0)
        feature_cost_per_gram += rate
        if debug:
            charge_descriptions.append(f"Palletization: {currency_symbol}{rate:.3f}")

    # Small batch printing add-on
    if float(row.get("potential_quantity") or 0) <= 50000:
        rate = conversion_rate.get("printing_small_batch_rate", 0)
        feature_cost_per_gram += rate
        if debug:
            charge_descriptions.append(f"Small Batch: {currency_symbol}{rate:.3f}")

    total_per_gram = conv_rate_per_gram + feature_cost_per_gram

    return total_per_gram, charge_descriptions


def generate_item_description(
    doc, item, manu_row, conversion_rates, rm_rate_per_gram, bag_weight
):
   
    manufacturing_at = (item.get("custom_manufacturing_at") or "India").strip().title()

    shipping_address = (
        frappe.get_doc("Address", doc.shipping_address_name)
        if doc.get("shipping_address_name")
        else None
    )
    shipping_country = shipping_address.country if shipping_address else "Not Set"

    exchange_rate = flt(doc.get("custom_exchange_price_for_rm_value", 89.77))

    rm_value_inr = flt(doc.get("custom_rm_value", 0))
    rm_type = doc.get("custom_rm_type", "Not Set")
    rm_value_usd = rm_value_inr / exchange_rate
    rm_per_gram_usd = rm_value_usd / 1_000_000
    rm_per_bag_usd = rm_per_gram_usd * bag_weight

    conversion_total = flt(item.get('custom_conversion_value', 0))
    conversion_per_gram_usd = conversion_total / 1_000_000
    conversion_per_bag_usd = conversion_per_gram_usd * bag_weight

    freight_details = get_freight_charges_breakdown(doc, item, shipping_country)
    freight_per_bag = freight_details['freight_charge']

    if freight_per_bag > 0:
        freight_per_bag_usd = freight_per_bag / exchange_rate
    else:
        freight_per_bag_usd = 0

    total_per_bag_usd = rm_per_bag_usd + conversion_per_bag_usd + freight_per_bag_usd

    # Get rate from item (should match calculated total)
    item_rate = flt(item.get('rate', 0))

    # Currency display
    currency = "USD"
    currency_symbol = "$"

    # Conversion breakdown for features
    conv_rate_per_gram, conv_breakdown = calculate_bag_rate(
        manu_row, conversion_rates, debug=True
    )

    # Build formulas for display
    rm_formula_detail = f"₹{rm_value_inr:,.2f} ÷ {exchange_rate:.2f} = ${rm_value_usd:,.6f}"
    conv_formula_detail = f"{conversion_total:,.2f} ÷ 1,000,000 = ${conversion_per_gram_usd:.12f}/gram"

    # Features HTML
    features_html = ""
    for desc in conv_breakdown:
        if desc:
            features_html += f'<tr><td style="padding:6px;border:1px solid #ccc;background-color:transparent;" colspan="2">{desc}</td></tr>'

    # Freight row
    freight_row = ""
    if True:
        incoterm = doc.get('incoterm') if isinstance(doc, dict) else getattr(doc, 'incoterm', '')

        # Build freight label
        if incoterm in ["CIF", "CFR", "CF"]:
            port_from = doc.get('custom_port_of_loading') if isinstance(doc, dict) else getattr(doc, 'custom_port_of_loading', '')
            port_to = doc.get('custom_delivery_port') if isinstance(doc, dict) else getattr(doc, 'custom_delivery_port', '')
            if port_from and port_to:
                freight_label = f"{incoterm}: {port_from} → {port_to}"
            else:
                freight_label = f"{incoterm} Freight"
        elif incoterm == "FOB":
            port = doc.get('custom_port_of_loading') if isinstance(doc, dict) else getattr(doc, 'custom_port_of_loading', '')
            freight_label = f"FOB {port}" if port else "FOB Freight"
        else:
            freight_label = f"{incoterm} Freight" if incoterm else "Freight Charges"

        freight_row = f"""
        <tr>
            <td style="padding:8px;border:1px solid #28a745;background-color:transparent;">{freight_label}</td>
            <td style="padding:8px;border:1px solid #28a745;text-align:right;">{currency_symbol}{freight_per_bag_usd:.8f}</td>
        </tr>"""

    # Build comprehensive HTML description
    html = f"""
    <div style="font-family:Arial,sans-serif;font-size:13px;line-height:1.6;color:#333;">

        <table style="width:100%;border-collapse:collapse;margin-bottom:10px;border:2px solid #007bff;">
            <tr>
                <td colspan="4" style="padding:10px;border:1px solid #007bff;font-weight:bold;background-color:transparent;color:black;text-align:center;">
                    QUOTATION ITEM DETAILS
                </td>
            </tr>
            <tr style="background-color:transparent;">
                <td colspan="4" style="padding:8px;border:1px solid #007bff;font-weight:bold;">Basic Information</td>
            </tr>
            <tr>
                <td style="padding:8px;border:1px solid #007bff;width:20%;background-color:transparent;font-weight:bold;">Item</td>
                <td style="padding:8px;border:1px solid #007bff;width:30%;">{item.get('item_code', 'N/A')}</td>
                <td style="padding:8px;border:1px solid #007bff;width:20%;background-color:transparent;font-weight:bold;">Quantity</td>
                <td style="padding:8px;border:1px solid #007bff;width:30%;">{item.get('qty', 0):,.0f} bags</td>
            </tr>
            <tr>
                <td style="padding:8px;border:1px solid #007bff;background-color:transparent;font-weight:bold;">Manufacturing</td>
                <td style="padding:8px;border:1px solid #007bff;">{manufacturing_at}</td>
                <td style="padding:8px;border:1px solid #007bff;background-color:transparent;font-weight:bold;">Shipping To</td>
                <td style="padding:8px;border:1px solid #007bff;">{shipping_country}</td>
            </tr>
            <tr>
                <td style="padding:8px;border:1px solid #007bff;background-color:transparent;font-weight:bold;">Bag Weight</td>
                <td style="padding:8px;border:1px solid #007bff;">{bag_weight:.2f}g</td>
                <td style="padding:8px;border:1px solid #007bff;background-color:transparent;font-weight:bold;">Exchange Rate</td>
                <td style="padding:8px;border:1px solid #007bff;">{exchange_rate:.2f} INR/USD</td>
            </tr>
        </table>

        <table style="width:100%;border-collapse:collapse;margin-bottom:10px;border:2px solid #dc3545;">
            <tr>
                <td colspan="2" style="padding:10px;border:1px solid #dc3545;font-weight:bold;background-color:transparent;color:black;text-align:center;">
                    Raw Material (RM) Breakdown
                </td>
            </tr>
            <tr>
                <td style="padding:8px;border:1px solid #dc3545;width:60%;background-color:transparent;">RM Type</td>
                <td style="padding:8px;border:1px solid #dc3545;text-align:right;">{rm_type}</td>
            </tr>
            <tr>
                <td style="padding:8px;border:1px solid #dc3545;background-color:transparent;">RM Value</td>
                <td style="padding:8px;border:1px solid #dc3545;text-align:right;">₹{rm_value_inr:,.2f}</td>
            </tr>
        </table>

        <table style="width:100%;border-collapse:collapse;margin-bottom:10px;border:2px solid #ff9800;">
            <tr>
                <td colspan="2" style="padding:10px;border:1px solid #ff9800;font-weight:bold;background-color:transparent;color:black;text-align:center;">
                    Conversion Breakdown
                </td>
            </tr>
            <tr>
                <td style="padding:8px;border:1px solid #ff9800;width:60%;background-color:transparent;">Conversion Total</td>
                <td style="padding:8px;border:1px solid #ff9800;text-align:right;">{conversion_total:,.6f}</td>
            </tr>
            <tr>
                <td colspan="2" style="padding:8px;border:1px solid #ff9800;font-weight:bold;background-color:transparent;">Applied Features</td>
            </tr>
            {features_html}
        </table>

        <table style="width:100%;border-collapse:collapse;margin-bottom:10px;border:2px solid #17a2b8;">
            <tr>
                <td colspan="2" style="padding:10px;border:1px solid #17a2b8;font-weight:bold;background-color:transparent;color:black;text-align:center;">
                    Freight Charges Breakdown
                </td>
            </tr>
            <tr>
                <td style="padding:8px;border:1px solid #17a2b8;width:40%;background-color:transparent;font-weight:bold;">Incoterm</td>
                <td style="padding:8px;border:1px solid #17a2b8;">{freight_details['incoterm']}</td>
            </tr>
            <tr>
                <td style="padding:8px;border:1px solid #17a2b8;background-color:transparent;font-weight:bold;">Port of Loading</td>
                <td style="padding:8px;border:1px solid #17a2b8;">{freight_details['port_of_loading']}</td>
            </tr>
            <tr>
                <td style="padding:8px;border:1px solid #17a2b8;background-color:transparent;font-weight:bold;">Delivery Port</td>
                <td style="padding:8px;border:1px solid #17a2b8;">{freight_details['delivery_port']}</td>
            </tr>
            <tr>
                <td style="padding:8px;border:1px solid #17a2b8;background-color:transparent;font-weight:bold;">Container Size</td>
                <td style="padding:8px;border:1px solid #17a2b8;">{freight_details['container_size']}</td>
            </tr>
        </table>

        <table style="width:100%;border-collapse:collapse;margin-bottom:10px;border:2px solid #28a745;">
            <tr>
                <td colspan="2" style="padding:10px;border:1px solid #28a745;font-weight:bold;background-color:transparent;color:black;text-align:center;">
                    FINAL CALCULATION
                </td>
            </tr>
            <tr>
                <td style="padding:8px;border:1px solid #28a745;width:60%;background-color:transparent;">RM Cost per Bag</td>
                <td style="padding:8px;border:1px solid #28a745;text-align:right;">${rm_per_bag_usd:.8f}</td>
            </tr>
            <tr>
                <td style="padding:8px;border:1px solid #28a745;background-color:transparent;">Conversion Cost per Bag</td>
                <td style="padding:8px;border:1px solid #28a745;text-align:right;">${conversion_per_bag_usd:.8f}</td>
            </tr>
            {freight_row}
            <tr style="background-color:#d1ecf1;">
                <td style="padding:10px;border:1px solid #28a745;font-weight:bold;font-size:14px;">QUOTED RATE PER BAG</td>
                <td style="padding:10px;border:1px solid #28a745;font-weight:bold;font-size:14px;text-align:right;color:#004085;">
                    ${item_rate:.8f}
                </td>
            </tr>
            <tr style="background-color:#d4edda;">
                <td style="padding:10px;border:1px solid #28a745;font-weight:bold;font-size:14px;">
                    TOTAL ({item.get('qty', 0):,.0f} bags)
                </td>
                <td style="padding:10px;border:1px solid #28a745;font-weight:bold;font-size:15px;text-align:right;color:#155724;">
                    ${flt(item.get('amount', 0)):,.2f}
                </td>
            </tr>
        </table>
    </div>
    """

    return html.strip()




def calculate_quotation_rates_internal(doc, prev_rm_type=None, prev_currency=None):

    # Normalise access to items + opportunity
    if isinstance(doc, dict):
        items = doc.get("items", [])
        opportunity = doc.get("opportunity")
    else:
        items = doc.items
        opportunity = doc.opportunity

    # Keep silent no-op when no items or opportunity
    if not opportunity or not items:
        return doc

    # Decide whether to preserve an existing display exchange rate
    preserve_existing_rate = False
    try:
        if isinstance(doc, dict):
            if not doc.get("__islocal") and doc.get(
                "custom_exchange_price_for_rm_value"
            ) not in (
                None,
                "",
                0,
                "0",
            ):
                preserve_existing_rate = True
        else:
            if getattr(doc, "custom_exchange_price_for_rm_value", None) not in (
                None,
                "",
                0,
                "0",
            ):
                preserve_existing_rate = True
    except Exception:
        preserve_existing_rate = False

    try:
        opp_doc = frappe.get_doc("Opportunity", opportunity)

        # Shipping info
        shipping_address_name = (
            doc.get("shipping_address_name")
            if isinstance(doc, dict)
            else doc.shipping_address_name
        )
        shipping_address = (
            frappe.get_doc("Address", shipping_address_name)
            if shipping_address_name
            else None
        )
        shipping_country = shipping_address.country if shipping_address else ""

        # Current currency
        current_currency = (
            doc.get("currency") if isinstance(doc, dict) else doc.currency
        )

        for _item in doc.get("items", []) if isinstance(doc, dict) else doc.items:
            if shipping_country == "India" and current_currency != "INR":
                if isinstance(doc, dict):
                    doc["currency"] = "INR"
                else:
                    doc.currency = "INR"
            else:
                if isinstance(doc, dict):
                    doc["currency"] = current_currency or "USD"
                else:
                    doc.currency = current_currency or "USD"

        rm_rate_per_gram, display_usd_rate, rate_provider = get_rm_rate(
            doc,
            prev_rm_type=prev_rm_type,
            preserve_exchange_rate=preserve_existing_rate,
        )

        # Set / preserve display USD→INR
        if not preserve_existing_rate:
            if isinstance(doc, dict):
                doc["custom_exchange_price_for_rm_value"] = display_usd_rate
                doc["custom_exchange_rate_provider"] = rate_provider
            else:
                doc.custom_exchange_price_for_rm_value = display_usd_rate
                doc.custom_exchange_rate_provider = rate_provider
        else:
            if isinstance(doc, dict):
                doc["custom_exchange_rate_provider"] = doc.get(
                    "custom_exchange_rate_provider"
                )
            else:
                doc.custom_exchange_rate_provider = getattr(
                    doc, "custom_exchange_rate_provider", None
                )

        for item in items:
            if isinstance(item, dict):
                item_code = item.get("item_code")
                manufacturing_at = (
                    (item.get("custom_manufacturing_at") or "").strip().lower()
                )
                item_qty = flt(item.get("qty", 0))
            else:
                item_code = item.item_code
                manufacturing_at = (item.custom_manufacturing_at or "").strip().lower()
                item_qty = flt(item.qty)

            # Match manufacturing row by item_code
            manu_row = None
            for row in opp_doc.custom_manufacturing_:
                if row.manufacturing_sample_id == item_code:
                    manu_row = row
                    break

            if not manu_row:
                continue

            bag_weight = flt(manu_row.considered_bag_weight or 0)
            if bag_weight <= 0:
                continue

            # Get conversion rates for this manufacturing location
            conversion_rates = get_conversion_rates_by_location(
                manufacturing_at, shipping_country
            )

            # Existing conversion value
            if isinstance(item, dict):
                current_conv_value = item.get("custom_conversion_value", 0)
            else:
                current_conv_value = item.custom_conversion_value

            # Auto-calc conversion value if not set
            if not current_conv_value or flt(current_conv_value) == 0.0:
                conversion_value, description = calculate_bag_rate(
                    manu_row, conversion_rates, debug=False
                )
                if isinstance(item, dict):
                    item["custom_conversion_value"] = flt(conversion_value)
                else:
                    item.custom_conversion_value = flt(conversion_value)
                current_conv_value = flt(conversion_value)

            # Per-gram conversion rate: INR/KG or USD/MT
            conversion_type = conversion_rates.get("conversion_type", 0)
            if conversion_type == 1.0:
                conv_rate_per_gram = flt(current_conv_value) / 1000
            else:
                conv_rate_per_gram = flt(current_conv_value) / 1_000_000

            # Final bag rate
            rate_per_bag = (rm_rate_per_gram + conv_rate_per_gram) * bag_weight

            # Update item
            if isinstance(item, dict):
                item["custom_custom_base_rate"] = flt(rate_per_bag)
                item["rate"] = flt(rate_per_bag)
                item["amount"] = flt(rate_per_bag) * item_qty

                item["description"] = generate_item_description(
                    doc, item, manu_row, conversion_rates, rm_rate_per_gram, bag_weight
                )

                # custom_quotation_rate in custom_conversion_currency (if any)
                custom_currency = (doc.get("custom_conversion_currency") or "").strip()
                if custom_currency:
                    try:
                        target_currency = custom_currency

                        shipping_address_obj = (
                            frappe.get_doc("Address", doc.get("shipping_address_name"))
                            if doc.get("shipping_address_name")
                            else None
                        )
                        shipping_country_obj = (
                            shipping_address_obj.country if shipping_address_obj else ""
                        )
                        rm_type = doc.get("custom_rm_type")

                        if shipping_country_obj == "India" and rm_type in [
                            "Domestic",
                            "Deemed",
                        ]:
                            source_currency = "INR"
                        else:
                            source_currency = doc.get("currency") or "USD"

                        if target_currency != source_currency:
                            conv_rate = convert_currency(
                                1, source_currency, target_currency
                            )
                            if conv_rate is not None:
                                item["custom_quotation_rate"] = flt(
                                    item["rate"] * conv_rate
                                )
                            else:
                                item["custom_quotation_rate"] = item["rate"]
                        else:
                            item["custom_quotation_rate"] = item["rate"]
                    except Exception:
                        item["custom_quotation_rate"] = item["rate"]
                else:
                    item["custom_quotation_rate"] = item["rate"]
            else:
                item.custom_custom_base_rate = flt(rate_per_bag)
                item.rate = flt(rate_per_bag)
                item.amount = item.rate * item_qty

                item.description = generate_item_description(
                    doc, item, manu_row, conversion_rates, rm_rate_per_gram, bag_weight
                )

                custom_currency = (doc.custom_conversion_currency or "").strip()
                if custom_currency:
                    try:
                        target_currency = custom_currency

                        shipping_address_obj = (
                            frappe.get_doc("Address", doc.shipping_address_name)
                            if getattr(doc, "shipping_address_name", None)
                            else None
                        )
                        shipping_country_obj = (
                            shipping_address_obj.country if shipping_address_obj else ""
                        )
                        rm_type = doc.get("custom_rm_type")

                        if shipping_country_obj == "India" and rm_type in [
                            "Domestic",
                            "Deemed",
                        ]:
                            source_currency = "INR"
                        else:
                            source_currency = doc.currency or "USD"

                        if target_currency != source_currency:
                            conv_rate = convert_currency(
                                1, source_currency, target_currency
                            )
                            if conv_rate is not None:
                                item.custom_quotation_rate = flt(item.rate * conv_rate)
                            else:
                                item.custom_quotation_rate = item.rate
                        else:
                            item.custom_quotation_rate = item.rate
                    except Exception:
                        item.custom_quotation_rate = item.rate
                else:
                    item.custom_quotation_rate = item.rate

        if not isinstance(doc, dict):
            doc.calculate_taxes_and_totals()

    except Exception as e:
        frappe.log_error(
            f"Error in calculate_quotation_rates_internal: {str(e)}\n{traceback.format_exc()}",
            "Quotation Rate Calculation Error",
        )
        frappe.msgprint(_("Error calculating rates. Please check the error log."))

    return doc


@frappe.whitelist()
def calculate_quotation_rates(doc, prev_rm_type=None, prev_currency=None):

    response = {"success": False, "message": "Something went wrong!"}

    try:
        if isinstance(doc, str):
            doc_dict = json.loads(doc)
            doc_obj = frappe._dict(doc_dict)
        else:
            doc_obj = doc

        updated_doc = calculate_quotation_rates_internal(
            doc_obj, prev_rm_type=prev_rm_type, prev_currency=prev_currency
        )

        # Build item payload
        items = []
        items_list = (
            updated_doc.get("items", [])
            if isinstance(updated_doc, dict)
            else updated_doc.items
        )

        for item in items_list:
            if isinstance(item, dict):
                items.append(
                    {
                        "name": item.get("name"),
                        "item_code": item.get("item_code"),
                        "custom_custom_base_rate": item.get("custom_custom_base_rate"),
                        "custom_conversion_value": item.get("custom_conversion_value"),
                        "rate": item.get("rate"),
                        "amount": item.get("amount"),
                        "description": item.get("description"),
                        "custom_quotation_rate": item.get(
                            "custom_quotation_rate", item.get("rate")
                        ),
                    }
                )
            else:
                items.append(
                    {
                        "name": item.name,
                        "item_code": item.item_code,
                        "custom_custom_base_rate": item.custom_custom_base_rate,
                        "custom_conversion_value": item.custom_conversion_value,
                        "rate": item.rate,
                        "amount": item.amount,
                        "description": item.description,
                        "custom_quotation_rate": getattr(
                            item, "custom_quotation_rate", item.rate
                        ),
                    }
                )

        # Currency code for display
        custom_conversion_currency_currency = None
        try:
            # updated_doc is always a frappe._dict here, so .get works
            if updated_doc.get("custom_conversion_currency"):
                custom_conversion_currency_currency = updated_doc.get(
                    "custom_conversion_currency"
                )
        except Exception:
            custom_conversion_currency_currency = None

        conversion_applied = []
        try:
            from tcb_crm.utils.currency import get_exchange_rates

            rates_data = get_exchange_rates()
            rates_map = (
                rates_data.get("rates", {}) if isinstance(rates_data, dict) else {}
            )
            provider = (
                rates_data.get("source") if isinstance(rates_data, dict) else None
            )
            sources = (
                rates_data.get("sources") if isinstance(rates_data, dict) else None
            )

            seen = set()
            for _item in items_list:
                shipping_address = (
                    frappe.get_doc("Address", updated_doc.shipping_address_name)
                    if updated_doc.get("shipping_address_name")
                    else None
                )
                shipping_country = shipping_address.country if shipping_address else ""
                rm_type = updated_doc.get("custom_rm_type")

                if shipping_country == "India" and rm_type in [
                    "Domestic",
                    "Deemed",
                ]:
                    source_currency = "INR"
                else:
                    source_currency = updated_doc.get("currency") or "USD"

                target_currency = updated_doc.get("custom_conversion_currency")
                if target_currency and target_currency != source_currency:
                    conv = None
                    if source_currency in rates_map and target_currency in rates_map:
                        try:
                            conv = float(rates_map[target_currency]) / float(
                                rates_map[source_currency]
                            )
                        except Exception:
                            conv = None

                    if conv is None:
                        conv = convert_currency(1, source_currency, target_currency)

                    if conv:
                        provider_label = provider
                        if provider == "aggregated" and isinstance(sources, dict):
                            provider_label = (
                                f"aggregated:{','.join(sorted(sources.keys()))}"
                            )
                        key = (
                            source_currency,
                            target_currency,
                            round(float(conv), 12),
                            provider_label,
                        )
                        if key not in seen:
                            conversion_applied.append(
                                {
                                    "source": source_currency,
                                    "target": target_currency,
                                    "rate": round(float(conv), 6),
                                    "provider": provider_label,
                                }
                            )
                            seen.add(key)
        except Exception:
            conversion_applied = []

        response["success"] = True
        response["message"] = "Rates calculated successfully."
        response["data"] = {
            "items": items,
            "custom_rm_value": updated_doc.custom_rm_value,
            "currency": updated_doc.currency,
            "custom_exchange_price_for_rm_value": updated_doc.get(
                "custom_exchange_price_for_rm_value", 1
            ),
            "custom_exchange_rate_provider": updated_doc.get(
                "custom_exchange_rate_provider"
            ),
            "custom_conversion_currency_currency": custom_conversion_currency_currency,
            "conversion_applied": conversion_applied,
        }

    except Exception:
        frappe.log_error(
            "Error in calculate_quotation_rates API", traceback.format_exc()
        )
        response["message"] = "Error calculating quotation rates."

    return response


@frappe.whitelist()
def get_conversion_for_manufacturing(manufacturing_at, doc, item_code=0):
    try:
        doc = json.loads(doc) if isinstance(doc, str) else doc
        doc_obj = frappe._dict(doc)

        if not doc_obj.get("opportunity"):
            return {"conversion_value": 0}

        opp_doc = frappe.get_doc("Opportunity", doc_obj.opportunity)
        shipping_address = (
            frappe.get_doc("Address", doc_obj.shipping_address_name)
            if doc_obj.get("shipping_address_name")
            else None
        )
        customer_country = shipping_address.country if shipping_address else ""

        manufacturing_at_lower = (manufacturing_at or "").strip().lower()
        conversion_rates = get_conversion_rates_by_location(
            manufacturing_at_lower, customer_country
        )

        if not conversion_rates:
            return {"conversion_value": 0}

        # Match opportunity manufacturing row
        matching_row = None
        for row in opp_doc.custom_manufacturing_:
            if row.manufacturing_sample_id == item_code:
                matching_row = row
                break

        if not matching_row:
            return {"conversion_value": 0}

        conversion_value, description = calculate_bag_rate(
            matching_row, conversion_rates, debug=False
        )
        return {"conversion_value": flt(conversion_value)}

    except Exception as e:
        frappe.log_error(f"Error in get_conversion_for_manufacturing: {str(e)}")
        return {"conversion_value": 0}


@frappe.whitelist()
def get_rm_for_type(
    rm_type,
    shipping_address_name=None,
    force_refresh=False,
    preserve_existing_rate=False,
    current_exchange_price=None,
    async_refresh=True,
    target_currency=None,
):

    try:
        # Fire refresh job if requested
        if str(force_refresh).lower() in ("true", "1", "yes"):
            try:
                if str(async_refresh).lower() in ("true", "1", "yes"):
                    try:
                        frappe.enqueue(
                            "tcb_crm.utils.currency.get_exchange_rates",
                            queue="short",
                            timeout=300,
                            kwargs={"force_refresh": True},
                        )
                    except Exception:
                        frappe.log_error(
                            "Failed to enqueue background exchange-rate refresh",
                            traceback.format_exc(),
                        )
                else:
                    from tcb_crm.utils.currency import get_exchange_rates

                    get_exchange_rates(force_refresh=True)
            except Exception:
                frappe.log_error(
                    "Failed to force-refresh exchange rates for RM fetch",
                    traceback.format_exc(),
                )

        doc = {
            "custom_rm_type": rm_type,
            "custom_rm_value": None,
            "shipping_address_name": shipping_address_name,
        }

        if str(preserve_existing_rate).lower() in (
            "true",
            "1",
            "yes",
        ) and current_exchange_price not in (None, ""):
            doc["custom_exchange_price_for_rm_value"] = current_exchange_price

        prefer_cached = False
        if str(force_refresh).lower() in ("true", "1", "yes") and str(
            async_refresh
        ).lower() in ("true", "1", "yes"):
            prefer_cached = True

        rm_rate_per_gram, display_usd_rate, provider = get_rm_rate(
            doc,
            preserve_exchange_rate=str(preserve_existing_rate).lower()
            in ("true", "1", "yes"),
            prefer_cached_rates=prefer_cached,
        )

        rm_conversion = None
        if target_currency:
            try:
                shipping_address = (
                    frappe.get_doc("Address", shipping_address_name)
                    if shipping_address_name
                    else None
                )
                shipping_country = shipping_address.country if shipping_address else ""

                if shipping_country == "India" and doc.get("custom_rm_type") in [
                    "Domestic",
                    "Deemed",
                ]:
                    source_currency = "INR"
                else:
                    source_currency = doc.get("currency") or "USD"

                if source_currency != target_currency:
                    conv = convert_currency(1, source_currency, target_currency)

                    provider_label = None
                    try:
                        from tcb_crm.utils.currency import get_exchange_rates

                        rates_data = get_exchange_rates()
                        provider_label = (
                            rates_data.get("source")
                            if isinstance(rates_data, dict)
                            else None
                        )
                        if provider_label == "aggregated" and isinstance(
                            rates_data.get("sources"), dict
                        ):
                            provider_label = f"aggregated:{','.join(sorted(rates_data.get('sources').keys()))}"
                    except Exception:
                        provider_label = None

                    if conv is not None:
                        rm_conversion = {
                            "source": source_currency,
                            "target": target_currency,
                            "rate": round(float(conv), 6),
                            "provider": provider_label,
                        }
            except Exception:
                rm_conversion = None

        return {
            "custom_rm_value": doc.get("custom_rm_value"),
            "rm_rate_per_gram": rm_rate_per_gram,
            "custom_exchange_price_for_rm_value": display_usd_rate,
            "custom_exchange_rate_provider": provider,
            "rm_conversion": rm_conversion,
        }
    except Exception:
        frappe.log_error("Error in get_rm_for_type", traceback.format_exc())
        return {
            "custom_rm_value": 0,
            "rm_rate_per_gram": 0,
            "custom_exchange_price_for_rm_value": 1,
            "custom_exchange_rate_provider": None,
        }


def on_validate(doc, method):
    if doc.quotation_to == "Opportunity":
        doc.taxes_and_charges = None
        doc.taxes = []
        doc.tax_category = None
    calculate_quotation_rates_internal(doc)
    calculate_freight_charges(doc)


@frappe.whitelist()
def refresh_quotation_exchange_rate(name):
    try:
        q = frappe.get_doc("Quotation", name)
        if not q:
            return {"success": False, "message": "Quotation not found"}

        res = get_rm_for_type(
            q.custom_rm_type,
            q.shipping_address_name,
            force_refresh=True,
            preserve_existing_rate=False,
            current_exchange_price=None,
            async_refresh=False,
        )
        if res and res.get("custom_exchange_price_for_rm_value"):
            q.custom_exchange_price_for_rm_value = res.get(
                "custom_exchange_price_for_rm_value"
            )
            q.custom_exchange_rate_provider = res.get("custom_exchange_rate_provider")
            if res.get("custom_rm_value") is not None:
                q.custom_rm_value = res.get("custom_rm_value")

            calculate_quotation_rates_internal(q)
            q.save()
            return {
                "success": True,
                "new_rate": q.custom_exchange_price_for_rm_value,
                "provider": q.custom_exchange_rate_provider,
            }

        return {"success": False, "message": "Could not fetch live rate"}
    except Exception:
        frappe.log_error(
            "Error in refresh_quotation_exchange_rate", traceback.format_exc()
        )
        return {"success": False, "message": "Error refreshing exchange rate"}


def before_save(doc, method):
    if doc.shipping_address_name:
        shipping_address = frappe.get_doc("Address", doc.shipping_address_name)
        if shipping_address.country == "India" and doc.currency != "INR":
            doc.currency = "INR"

    try:
        conversion_currency = doc.get("custom_conversion_currency")
        total = doc.get("total")
        if conversion_currency and doc.get("currency") != conversion_currency:
            custom_total_after_conversion = convert_currency(
                total, doc.get("currency"), conversion_currency
            )
            doc.custom_total_after_conversion = flt(custom_total_after_conversion)
        elif doc.get("currency") == conversion_currency:
            doc.custom_total_after_conversion = total
    except Exception:
        pass



def calculate_freight_charges(doc):

    # frappe.msgprint(f'{doc.incoterm}')
    if not doc.incoterm or doc.incoterm == "EXW" or doc.incoterm == "Ex Works":
        doc.custom_delivery_port = ""
        doc.custom_container_size = ""
        return
    elif doc.incoterm == "FOR" or doc.incoterm == "Free On Board":
        port_of_loading = doc.custom_port_of_loading = ""
        delivery_port = doc.custom_delivery_port = ""
        container_size = doc.custom_container_size = ""

    elif doc.incoterm == "FOB" or doc.incoterm == "Free On Board":
        port_of_loading = doc.custom_port_of_loading or ""
        delivery_port = doc.delivery_port = ""
        container_size = doc.container_size = ""

    else:
        port_of_loading = doc.custom_port_of_loading or ""
        delivery_port = doc.custom_delivery_port or ""
        container_size = doc.custom_container_size or ""

    for item in doc.items:
        shipping_info = _get_shipping_info(doc, item)

        if not shipping_info:
            return

        try:
            _calculate_item_freight(
                item,
                shipping_info,
                port_of_loading,
                delivery_port,
                container_size,
            )
        except Exception as e:
            frappe.log_error(
                f"Freight calculation error for {item.item_code}: {str(e)}"
            )
            frappe.msgprint(
                f"Error calculating freight for item {item.item_code}: {str(e)}",
                alert=True,
            )


def _get_shipping_info(doc, item):

    if not doc.shipping_address_name:
        return None

    manufacturing_at = (item.custom_manufacturing_at or "").strip().lower()

    shipping_address = frappe.get_doc("Address", doc.shipping_address_name)

    shipping_country = (shipping_address.country or "").strip().lower()

    if manufacturing_at == "india" and shipping_country == "india":

        return {
            "country": shipping_country,
            "type": "india_domestic",
            "destination": getattr(shipping_address, "custom_destination", None),
        }
    elif manufacturing_at == "india" and shipping_country != "india":

        return {
            "country": shipping_country,
            "type": "india_international",
            "destination": getattr(shipping_address, "custom_destination", None),
        }
    elif manufacturing_at == "usa" and shipping_country == "united states":

        return {
            "country": "usa",
            "type": "usa_domestic",
            "destination": getattr(shipping_address, "custom_destination", None),
        }
    elif manufacturing_at == "usa" and shipping_country != "united states":

        return {
            "country": shipping_country,
            "type": "usa_international",
            "destination": getattr(shipping_address, "custom_destination", None),
        }


def _calculate_item_freight(
    item, shipping_info, port_of_loading, delivery_port, container_size
):
    bags_per_pallet = flt(item.custom_bags_per_pallet__bale or 0)
    pallets_per_container = flt(item.custom_bale__pallet_per_container__truck or 0)

    if not bags_per_pallet:
        frappe.throw(f"Enter Bags Per (Pallet / Bale) for item: {item.item_code}")

    if not pallets_per_container:
        frappe.throw(
            f"Enter (Bale / Pallet) Per (Container / Truck) for item: {item.item_code}"
        )

    total_bags = bags_per_pallet * pallets_per_container
    manufacturing_at = (
        (item.get("custom_manufacturing_at", "USA") or "").strip().lower()
    )
    shipping_country = shipping_info["country"]
    shipping_type = shipping_info["type"]
    destination = shipping_info["destination"]

    # Domestic shipping (same country as manufacturing)
    if shipping_country == manufacturing_at:

        _apply_domestic_freight(
            item,
            shipping_country,
            shipping_type,
            destination,
            pallets_per_container,
            total_bags,
        )
    # International but no delivery port → up to port_of_loading only
    elif not delivery_port:
        _apply_port_of_loading_freight(
            item,
            shipping_country,
            shipping_type,
            port_of_loading,
            pallets_per_container,
            total_bags,
        )
    # Full international freight
    elif port_of_loading and delivery_port and container_size:
        _apply_international_freight(
            item,
            shipping_country,
            shipping_type,
            port_of_loading,
            delivery_port,
            container_size,
            pallets_per_container,
            total_bags,
        )
    else:
        frappe.msgprint(
            f"Incomplete shipping information for item {item.item_code}. "
            "Port of loading, delivery port, and container size are required for international shipping.",
            alert=True,
        )


def _get_country_config(country):

    configs = {
        "india_domestic": {
            "domestic_delivery_type": "India Domestic",
            "rate_field": "inr_per_truck",
        },
        "india_international": {
            "domestic_delivery_type": "India Domestic",
            "rate_field": "inr_per_truck",
            "international_delivery_type": "India International",
            "price_field": "container_price",
        },
        "usa_domestic": {
            "domestic_delivery_type": "USA Domestic",
            "rate_field": "usd_per_pallet",
        },
        "usa_international": {
            "domestic_delivery_type": "USA Domestic",
            "rate_field": "usd_per_pallet",
            "international_delivery_type": "USA International",
            "price_field": "container_price",
        },
    }
    return configs.get(country, configs["usa_domestic"])


def _apply_domestic_freight(
    item, country, type, destination, pallets_per_container, total_bags
):
    config = _get_country_config(type)

    freight_list = frappe.get_list(
        "Freight Master",
        filters={
            "destination": destination,
            "delivery_type": config["domestic_delivery_type"],
        },
        fields=["name", "destination", config["rate_field"]],
        order_by="date desc",
        limit_page_length=1,
    )

    if not freight_list:
        frappe.msgprint(
            f"No freight rate found for destination: {destination} ({config['domestic_delivery_type']})",
            alert=True,
        )
        return

    freight_rate = flt(freight_list[0][config["rate_field"]])

    if type == "usa_domestic":
        total_pallet = pallets_per_container * freight_rate
        freight_per_bag = total_pallet / total_bags
        details = f"Pallets: {pallets_per_container:,.0f} x Rate"

    else:
        freight_per_bag = freight_rate / total_bags
        details = f"{total_bags:,.0f} bags"


    item.rate = flt(item.rate) + freight_per_bag


def _apply_port_of_loading_freight(
    item, country, type, port_of_loading, pallets_per_container, total_bags
):

    if not port_of_loading:
        frappe.msgprint(
            f"Port of loading not specified for item {item.item_code}",
            alert=True,
        )
        return

    config = _get_country_config(type)

    freight_list = frappe.get_list(
        "Freight Master",
        filters={
            "destination": port_of_loading,
            "delivery_type": config["domestic_delivery_type"],
        },
        fields=["name", "destination", config["rate_field"]],
        order_by="date desc",
        limit_page_length=1,
    )

    if not freight_list:
        frappe.msgprint(
            f"No freight rate found for port: {port_of_loading} ({config['domestic_delivery_type']})",
            alert=True,
        )
        return

    freight_rate = flt(freight_list[0][config["rate_field"]])

    if type == "india_international":
        freight_rate = convert_currency(freight_rate, "INR", "USD")

    if type == "usa_international":
        total_pallet = pallets_per_container * freight_rate
        freight_per_bag = total_pallet / total_bags
        details = f"FOB {port_of_loading}"
    else:
        freight_per_bag = freight_rate / total_bags
        details = f"FOB {port_of_loading}"


    item.rate = flt(item.rate) + freight_per_bag


def _apply_international_freight(
    item,
    country,
    type,
    port_of_loading,
    delivery_port,
    container_size,
    pallets_per_container,
    total_bags,
):
    config = _get_country_config(type)

    port_freight = frappe.get_list(
        "Freight Master",
        filters={
            "port_name": delivery_port,
            "container_size": container_size,
            "delivery_type": config["international_delivery_type"],
        },
        fields=["name", "port_name", config["price_field"]],
        order_by="date desc",
        limit_page_length=1,
    )

    domestic_freight = frappe.get_list(
        "Freight Master",
        filters={
            "destination": port_of_loading,
            "delivery_type": config["domestic_delivery_type"],
        },
        fields=["name", "destination", config["rate_field"]],
        order_by="date desc",
        limit_page_length=1,
    )

    if not port_freight or not domestic_freight:
        missing = []
        if not port_freight:
            missing.append(f"port freight for {delivery_port}")
        if not domestic_freight:
            missing.append(f"domestic freight for {port_of_loading}")

        frappe.msgprint(
            f"Missing freight rates for item {item.item_code}: {', '.join(missing)}",
            alert=True,
        )
        return

    domestic_rate = flt(domestic_freight[0][config["rate_field"]])

    port_rate = flt(port_freight[0][config["price_field"]])

    if type == "india_international":
        domestic_rate = convert_currency(domestic_rate, "INR", "USD")

    if type == "usa_international":
        total_pallet = pallets_per_container * domestic_rate
        total_freight = (port_rate + total_pallet) / total_bags
    else:
        total_freight = (domestic_rate + port_rate) / total_bags

    details = f"{port_of_loading} → {delivery_port} ({container_size})"

    item.rate = flt(item.rate) + total_freight
