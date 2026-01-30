# Copyright (c) 2026, Shivam and contributors
# For license information, please see license.txt

import frappe
from frappe import _
from frappe.utils import flt

def execute(filters=None):
    columns = get_columns()
    data = get_data(filters)
    return columns, data

def get_columns():
    return [
        {
            "fieldname": "source_item_code",
            "label": _("Source Item"),
            "fieldtype": "Link",
            "options": "Item",
            "width": 120
        },
        {
            "fieldname": "customer_name",
            "label": _("Customer Name"),
            "fieldtype": "Data",
            "width": 150
        },
        {
            "fieldname": "quotation",
            "label": _("Quotation"),
            "fieldtype": "Link",
            "options": "Quotation",
            "width": 120
        },
        {
            "fieldname": "item_code",
            "label": _("Matched Item"),
            "fieldtype": "Link",
            "options": "Item",
            "width": 120
        },
        {
            "fieldname": "custom_rm_value",
            "label": _("RM Value"),
            "fieldtype": "Currency",
            "width": 100
        },
        {
            "fieldname": "custom_conversion_value",
            "label": _("Conversion Value"),
            "fieldtype": "Float",
            "width": 120
        },
        {
            "fieldname": "freight_value",
            "label": _("Freight Value"),
            "fieldtype": "Currency",
            "width": 100
        },
        {
            "fieldname": "total_bag_weight",
            "label": _("Total Bag Weight"),
            "fieldtype": "Float",
            "width": 120
        },
        {
            "fieldname": "rate",
            "label": _("Price"),
            "fieldtype": "Currency",
            "width": 100
        },
        {
            "fieldname": "transaction_date",
            "label": _("Date"),
            "fieldtype": "Date",
            "width": 100
        }
    ]

def get_data(filters):
    if not filters or not filters.get("quotation"):
        return []

    quotation_name = filters.get("quotation")
    tolerance = flt(filters.get("tolerance", 5))

    # 1. Get Items from the Source Quotation
    source_items = frappe.get_all("Quotation Item", 
                                  filters={"parent": quotation_name}, 
                                  fields=["item_code"])
    
    if not source_items:
        return []

    all_results = []

    # 2. Iterate each source item to find matches
    for src_item in source_items:
        item_code = src_item.item_code
        
        # Get source item properties
        props = get_item_properties(item_code)
        
        # If any key property is missing, skip
        if not props.get("Length") or not props.get("Width") or not props.get("Total weight"):
            continue

        # Calculate Ranges
        l_min, l_max = get_range(props["Length"], tolerance)
        w_min, w_max = get_range(props["Width"], tolerance)
        tw_min, tw_max = get_range(props["Total weight"], tolerance)
        valve_type = props.get("Valve Type")

        # 3. Find matching items (history)
        matching_items = find_matching_items(l_min, l_max, w_min, w_max, tw_min, tw_max, valve_type)
        
        if not matching_items:
            continue
            
        # Find Quotations for these items
        history = get_quotation_history(matching_items, quotation_name)
        
        for row in history:
            row["source_item_code"] = item_code
            row["total_bag_weight"] = matching_items.get(row["item_code"], {}).get("total_weight")
            
            # Calculate Derived Freight
            # Freight = Rate - Base Rate
            # If base rate is missing or 0, fallback to 0 or manual check
            rate = flt(row.get("rate"))
            base_rate = flt(row.get("base_rate_custom")) # Renamed to avoid confusion with internal field
            if base_rate:
                row["freight_value"] = rate - base_rate
            else:
                row["freight_value"] = 0

            all_results.append(row)

    return all_results

def get_range(value, tolerance_percent):
    val = flt(value)
    if val == 0:
        return 0, 0
    delta = val * (tolerance_percent / 100.0)
    return val - delta, val + delta

def get_item_properties(item_code):
    # Fetch properties from Item Property Detail
    prop_map = {
        "Length": "Length",
        "Width": "Width",
        "Total weight": "Total weight",
        "Valve Type": "Valve Type"
    }
    
    desired_props = list(prop_map.keys())
    
    # Needs to handle EAV lookup
    # We select item_property and value
    raw_props = frappe.get_all("Item Property Detail", 
                                filters={"parent": item_code, "item_property": ["in", desired_props]},
                                fields=["item_property", "value"])
    
    props = {}
    for p in raw_props:
        props[p.item_property] = p.value
        
    return props

def find_matching_items(l_min, l_max, w_min, w_max, tw_min, tw_max, valve_type):
    db = frappe.db
    
    valve_condition = ""
    start_params = [l_min, l_max, w_min, w_max, tw_min, tw_max]
    
    if valve_type:
        valve_clause = "JOIN `tabItem Property Detail` t3 ON t1.parent = t3.parent"
        valve_where = "AND t3.item_property = 'Valve Type' AND t3.value = %s"
        params = start_params + [valve_type]
    else:
        # If no valve type in source, do we ignore valve type filter?
        # Yes, purely strictly on dimensions/weight
        valve_clause = ""
        valve_where = ""
        params = start_params

    query = f"""
        SELECT t1.parent as item_code, t4.value as total_weight
        FROM `tabItem Property Detail` t1
        JOIN `tabItem Property Detail` t2 ON t1.parent = t2.parent
        JOIN `tabItem Property Detail` t4 ON t1.parent = t4.parent
        {valve_clause}
        WHERE 
            t1.item_property = 'Length' AND (CAST(t1.value AS DECIMAL(10,4)) BETWEEN %s AND %s) AND
            t2.item_property = 'Width' AND (CAST(t2.value AS DECIMAL(10,4)) BETWEEN %s AND %s) AND
            t4.item_property = 'Total weight' AND (CAST(t4.value AS DECIMAL(10,4)) BETWEEN %s AND %s)
            {valve_where}
    """
    
    results = db.sql(query, tuple(params), as_dict=True)
    
    items = {}
    for r in results:
        items[r.item_code] = {"total_weight": r.total_weight}
        
    return items

def get_quotation_history(matching_item_map, current_quotation):
    item_codes = list(matching_item_map.keys())
    if not item_codes:
        return []
        
    placeholders = ", ".join(["%s"] * len(item_codes))
    
    query = f"""
        SELECT 
            qi.item_code,
            q.party_name as customer_name,
            q.name as quotation,
            q.custom_rm_value,
            qi.custom_conversion_value,
            qi.custom_custom_base_rate as base_rate_custom,
            qi.rate,
            q.transaction_date
        FROM `tabQuotation Item` qi
        JOIN `tabQuotation` q ON qi.parent = q.name
        WHERE
            qi.item_code IN ({placeholders})
            AND q.docstatus < 2
            AND q.name != %s
        ORDER BY q.transaction_date DESC
    """
    
    params = item_codes + [current_quotation]
    
    data = frappe.db.sql(query, tuple(params), as_dict=True)
    return data
