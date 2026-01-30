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
            "label": _("Item Code"),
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
    frappe.log_error(title="Report Debug Filters", message=frappe.as_json(filters))
    if not filters or not filters.get("contact"):
        return []

    contact_name = filters.get("contact")
    contact_doc = frappe.get_doc("Contact", contact_name)
    
    target_contacts = []
    
    custom_company = contact_doc.get("custom_company_")
    
    if custom_company:
        contacts = frappe.get_all("Contact", 
                                  filters={"custom_company_": custom_company}, 
                                  fields=["name"])
        target_contacts = [c.name for c in contacts]
    else:
        filters = {}
        if contact_doc.first_name:
            filters["first_name"] = contact_doc.first_name
        if contact_doc.last_name:
            filters["last_name"] = contact_doc.last_name
            
        # Add custom_customer_type_
        customer_type = contact_doc.get("custom_customer_type_")
        if customer_type:
            filters["custom_customer_type_"] = customer_type
            
        if filters:
            contacts = frappe.get_all("Contact", filters=filters, fields=["name"])
            target_contacts = [c.name for c in contacts]
        else:
            # If no name/type to filter on, stick to just this contact
            target_contacts = [contact_name]

    if not target_contacts:
        return []
        
    placeholders = ", ".join(["%s"] * len(target_contacts))
    
    # Find Quotations linked to these contacts
    # The field in Quotation is `contact_person`
    
    query = f"""
        SELECT 
            q.party_name as customer_name,
            q.name as quotation,
            qi.item_code,
            q.custom_rm_value,
            qi.custom_conversion_value,
            qi.custom_custom_base_rate as base_rate_custom,
            qi.rate,
            qi.description,
            q.transaction_date
        FROM `tabQuotation` q
        JOIN `tabQuotation Item` qi ON q.name = qi.parent
        WHERE
            q.contact_person IN ({placeholders})
            AND q.docstatus < 2
        ORDER BY q.transaction_date DESC
    """
    
    raw_data = frappe.db.sql(query, tuple(target_contacts), as_dict=True)
    
    # Now we need 'total_bag_weight' and 'freight_value' derivation.
    item_codes = list(set([row.item_code for row in raw_data]))
    item_weights = get_item_weights(item_codes)
    
    for row in raw_data:
        row["total_bag_weight"] = item_weights.get(row.item_code, 0)
        
        # Freight = Rate - Base Rate
        rate = flt(row.get("rate"))
        base_rate = flt(row.get("base_rate_custom"))
        
        if base_rate:
            row["freight_value"] = rate - base_rate
        else:
            row["freight_value"] = 0
            
    return raw_data

def get_item_weights(item_codes):
    if not item_codes:
        return {}
        
    placeholders = ", ".join(["%s"] * len(item_codes))
    
    # Fetch Total Weight from Item Property Detail
    query = f"""
        SELECT parent, value 
        FROM `tabItem Property Detail`
        WHERE item_property = 'Total weight'
          AND parent IN ({placeholders})
    """
    
    try:
        results = frappe.db.sql(query, tuple(item_codes), as_dict=True)
        return {r.parent: flt(r.value) for r in results}
    except Exception:
        return {}
