import frappe
from frappe import _

def update_incoming_sample_specification(doc, method=None):
    if (
        doc.custom_customer_current_status == 'Already using any bag'
        and (doc.custom_sample or doc.custom_specification or doc.custom_both)
        and not doc.custom_incoming_sample_specification
    ):
        frappe.throw(_("Please Enter details in Incoming Sample tab."))

def before_save(doc, method=None):
    # Get the last used number from the database
    last_number = frappe.db.sql("""
        SELECT MAX(CAST(SUBSTRING(incoming_sample_id, 5) AS UNSIGNED)) as last_num
        FROM `tabIncoming Sample`
        WHERE incoming_sample_id LIKE 'INC-%'
    """, as_dict=True)
    
    current_number = last_number[0].get('last_num') or 0 if last_number else 0
    
    existing_ids = []
    
    for row in doc.custom_incoming_sample_specification:
        if row.incoming_sample_id and row.incoming_sample_id in existing_ids:
            current_number += 1
            row.incoming_sample_id = f"INC-{str(current_number).zfill(5)}"
        elif not row.incoming_sample_id:
            current_number += 1
            row.incoming_sample_id = f"INC-{str(current_number).zfill(5)}"
        
        existing_ids.append(row.incoming_sample_id)
        
        if not row.account:
            row.account = frappe.session.user
