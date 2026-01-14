import frappe
from frappe import _
from frappe.utils import today, format_date


def set_order_size_from_lead(doc, method):
    if doc.opportunity_from == "Lead" and doc.party_name:
        lead = frappe.get_doc("Lead", doc.party_name)
        if hasattr(lead, 'custom_order_size') and lead.custom_order_size:
            doc.custom_order_size = lead.custom_order_size


def generate_item_code_and_name(description):
    if not description:
        return None, None

    # Normalize separators
    separators = ["/", "-", "_"]
    for sep in separators:
        description = description.replace(sep, " ")

    parts = [p.strip() for p in description.split() if p.strip()]

    # Item Code
    base_code = "_".join(parts).upper()

    item_code = base_code
    counter = 1
    while frappe.db.exists("Item", item_code):
        item_code = f"{base_code}_{counter}"
        counter += 1

    # Item Name
    item_name = " - ".join(p.title() for p in parts)

    return item_code, item_name

def before_save_opportunity(doc, method):
    generate_unique_manufacturing_ids(doc)  
    create_item_from_samples(doc, method)
    add_item_by_sample(doc, method)

def generate_unique_manufacturing_ids(doc):
    try:
        last_id = frappe.db.sql("""
            SELECT MAX(CAST(SUBSTRING(manufacturing_sample_id, 6) AS UNSIGNED)) as last_num
            FROM `tabManufacturing Sample`
            WHERE manufacturing_sample_id LIKE 'MANU-%'
        """, as_dict=True)
        
        current_number = (last_id[0].get('last_num') or 0) if last_id else 0
        
        existing_ids = []
        
        for row in doc.get("custom_manufacturing_") or []:
            if not row.manufacturing_sample_id or row.manufacturing_sample_id in existing_ids:
                current_number += 1
                row.manufacturing_sample_id = f"MANU-{str(current_number).zfill(5)}"
                frappe.logger().info(f"Generated new ID: {row.manufacturing_sample_id} for row {row.idx}")
            
            existing_ids.append(row.manufacturing_sample_id)
            
    except Exception as e:
        frappe.log_error(
            message=str(e),
            title="Error generating unique manufacturing IDs"
        )
        frappe.throw(_("Error generating unique Manufacturing Sample IDs"))

@frappe.whitelist()
def generate_manufacturing_sample_id():
    try:
        last_id = frappe.db.sql("""
            SELECT MAX(CAST(SUBSTRING(manufacturing_sample_id, 6) AS UNSIGNED)) as last_num
            FROM `tabManufacturing Sample`
            WHERE manufacturing_sample_id LIKE 'MANU-%'
        """, as_dict=True)
        
        current_number = (last_id[0].get('last_num') or 0) + 1 if last_id else 1
        new_id = f"MANU-{str(current_number).zfill(5)}"
        
        frappe.logger().info(f"Generated Manufacturing Sample ID: {new_id}")
        return new_id
        
    except Exception as e:
        frappe.log_error(
            message=str(e),
            title="Error generating manufacturing sample ID"
        )
        frappe.throw(_("Error generating Manufacturing Sample ID. Please try again."))

@frappe.whitelist()
def get_incoming_sample_details(sample_id):
    try:
        if not sample_id or sample_id == '--None--':
            return None
            
        if not frappe.db.exists("Incoming Sample", sample_id):
            frappe.throw(_("Incoming Sample '{0}' not found").format(sample_id))
        
        doc = frappe.get_doc("Incoming Sample", sample_id)
        data = doc.as_dict()
        
        fields_to_remove = [
            'docstatus', 'doctype', 'parent', 'parenttype',
            'parentfield', 'idx', 'creation', 'modified',
            'modified_by', 'owner', '__islocal', '__unsaved'
        ]
        
        for field in fields_to_remove:
            data.pop(field, None)
        
        return data
        
    except frappe.PermissionError:
        frappe.throw(_("You don't have permission to view this Incoming Sample"))
    except Exception as e:
        frappe.log_error(
            message=str(e),
            title=f"Error fetching Incoming Sample: {sample_id}"
        )
        frappe.throw(_("Error fetching Incoming Sample details: {0}").format(str(e)))


# def create_item_from_samples(doc, method):
#     for row in doc.get("custom_manufacturing_") or []:
#         if not row.want_to_create_product_:
#             continue

#         if not row.manufacturing_sample_id:
#             frappe.throw(
#                 _("Manufacturing Sample ID is required in row {0}").format(row.idx)
#             )

#         frappe.msgprint(f'{row.manufacturing_sample_id}')
#         if frappe.db.exists("Item", row.manufacturing_sample_id):
#             continue
#         frappe.msgprint(f'{row.manufacturing_sample_id}')

#         try:
#             item_code, item_name = generate_item_code_and_name(row.item_description)

#             if not item_code:
#                 frappe.throw(
#                     _("Item Description is required to create Item (row {0})").format(row.idx)
#                 )
#             item = frappe.get_doc({
#                 "doctype": "Item",
#                 "item_code": row.manufacturing_sample_id,
#                 "item_name": "{0}-{1}".format(item_name, format_date(today())),
#                 "item_group": "Sample Bag",
#                 "description": row.item_description,
#             })


#             item.insert(ignore_permissions=True)
            
#             frappe.msgprint(
#                 _("Item '{0}' created successfully (row {1})").format(
#                     row.manufacturing_sample_id, row.idx
#                 )
#             )
#         except Exception as e:
#             frappe.log_error(
#                 message=str(e),
#                 title=f"Error creating item {row.manufacturing_sample_id}",
#             )
#             frappe.throw(
#                 _("Error creating item from row {0}: {1}").format(row.idx, str(e))
#             )

def create_item_from_samples(doc, method):
    for row in doc.get("custom_manufacturing_") or []:
        if not row.want_to_create_product_:
            continue

        if not row.manufacturing_sample_id:
            frappe.throw(
                _("Manufacturing Sample ID is required in row {0}").format(row.idx)
            )

        if frappe.db.exists("Item", row.manufacturing_sample_id):
            continue

        try:
            item_code, item_name = generate_item_code_and_name(row.item_description)

            if not item_code:
                frappe.throw(
                    _("Item Description is required to create Item (row {0})").format(row.idx)
                )
            
            # Create the Item document
            item = frappe.get_doc({
                "doctype": "Item",
                "item_code": row.manufacturing_sample_id,
                "item_name": "{0}-{1}".format(item_name, format_date(today())),
                "item_group": "Sample Bag",
                "description": row.item_description,
            })
            
            field_mappings = {
                "bag_material": "Bag Material",
                "bag_type": "Bag Type",
                "stitching_type": "Stitching Type",
                "valve_or_open_mouth": "Valve or Open Mouth",
                "bottom_patch_type": "Bottom Patch Type",
                "valve_type": "Valve Type",
                "valve_material": "Valve Material",
                "valve_direction": "Valve Direction",
                "number_of_ply": "Number Of Ply",
                "first_ply": "First Ply",
                "second_ply": "Second Ply",
                "length": "Length",
                "width": "Width",
                "stitch_single_fold_mm": "Stitch Single fold mm",
                "top_width": "Top Width",
                "bottom_width": "Bottom Width",
                "valve_depth": "Valve Depth",
                "extended_valve": "Extended Valve",
                "pocket": "Pocket",
                "gusset": "Gusset",
                "perforation": "Perforation",
                "bopp_micron": "BOPP Micron",
                "first_fabric_gsm": "First/Fabric GSM",
                "lamination_gsm": "Lamination GSM",
                "second_ply_gsm": "Second Ply GSM",
                "bag_overlap": "Bag Overlap",
                "packing": "Packing",
                "colour_of_base_fabric": "Colour of Base Fabric",
                "uv_s": "UV s",
                "uv_percent": "UV %",
                "griptech": "GripTech",
                "gsm_for_griptech": "GSM for Griptech",
                "total_weight": "Total weight",
                "remarks": "Remarks",
            }
            
            # Only add properties that have values
            for field_name, property_name in field_mappings.items():
                field_value = row.get(field_name)
                
                # Skip if value is None, empty string, or 0
                if field_value not in (None, "", 0, "0"):
                    item.append("custom_item_property_detail", {
                        "item_property": property_name,
                        "uom": None,  # Set UOM if you have specific UOM for each property
                        "value": str(field_value)
                    })

            # Insert the item with all non-empty properties
            item.insert(ignore_permissions=True)
            
            frappe.msgprint(
                _("Item '{0}' created successfully with {1} properties (row {2})").format(
                    row.manufacturing_sample_id, 
                    len(item.custom_item_property_detail),
                    row.idx
                )
            )
            
        except Exception as e:
            frappe.log_error(
                message=str(e),
                title=f"Error creating item {row.manufacturing_sample_id}",
            )
            frappe.throw(
                _("Error creating item from row {0}: {1}").format(row.idx, str(e))
            )

def add_item_by_sample(doc, method):
    existing_item_codes = {
        row.item_code 
        for row in doc.get("items") or [] if row.item_code
    }

    for row in doc.get("custom_manufacturing_") or []:
        msid = row.manufacturing_sample_id

        if not msid or msid in existing_item_codes or not row.get("want_to_create_product_"):
            continue

        item = frappe.db.get_value(
            "Item",
            {"item_code": msid},
            ["item_code", "item_name", "standard_rate", "description"],
            as_dict=True,
        )

        if not item:
            continue

        total_weight = row.get("considered_bag_weight", 0)

        if not total_weight:
            continue

        rate = 0
        qty = row.potential_quantity or 0
        amount = float(rate) * float(qty)

        doc.append(
            "items",
            {
                "item_code": item["item_code"],
                "item_name": item["item_name"],
                "description": item["description"],
                "qty": qty,
                "rate": rate,
                "amount": amount,
                "base_rate": rate,
                "base_amount": amount,
                "uom": "Nos",
                "conversion_factor": 1,
            },
        )

    # Calculate totals
    existing_total = sum(row.amount for row in doc.get("items") or [] if row.amount)
    doc.total = existing_total
    doc.base_total = existing_total

 
@frappe.whitelist()
def get_shipping_address(doctype, txt, searchfield, start, page_len, filters):
    lead = filters.get("lead")

    # address_links = frappe.db.get_list(
    #     "Dynamic Links",
    #     filters={"link_doctype": "Lead", "link_name": lead},
    #     fields=["name", "parent", "parenttype", "parentfield"]
    # )
    
    Address = frappe.qb.DocType("Address")
    DynamicLink = frappe.qb.DocType("Dynamic Link")

    # Query to fetch sales orders for the customer
    query = (
        frappe.qb.from_(DynamicLink)
        .join(Address)
        .on((Address.name == DynamicLink.parent) & (DynamicLink.parenttype == "Address"))        
        .select(
            Address.name,
            Address.address_type,
            Address.address_title,
        )
        .where((DynamicLink.link_doctype == "Lead") & (DynamicLink.link_name == lead) & (Address.address_type == "Shipping"))
    )
    
    records = query.run(as_dict=True)
    
    frappe.log_error("Address Options", records)

    address_links = [(x.get("name"), x.get("address_title")) for x in records]

    # return [[link] for link in address_links]
    return [link for link in address_links]