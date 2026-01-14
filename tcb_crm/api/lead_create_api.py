import frappe
import base64
import json
from frappe.utils import now


@frappe.whitelist(allow_guest=True)
def create_web_lead():
    try:
        data = frappe.local.form_dict

        name = data.get("customer_name")
        gender = data.get("gender")
        email = data.get("email")
        phone = data.get("phone")
        region = data.get("region")
        use_case = data.get("use_case")
        height = data.get("height")
        length = data.get("length")
        width = data.get("width")
        color = data.get("color")
        packaging = data.get("current_packaging")
        image_base = data.get("photo") 

        # Check required fields
        if not (name and email and region):
            return {
                "status": "error",
                "message": "Missing required fields (name, email, region)",
            }

        # Create Lead
        lead = frappe.get_doc({
            "doctype": "Lead",
            "first_name": name,
            "gender": gender,
            "email_id": email,
            "phone": phone,
            "territory": region,
            "source": "Website",
            "status": "Open",
            "custom_height":height,
            "length":length,
            "custom_width":width,
            "custom_color":color,
            "custom_currently_packaging_info" : packaging,
            "custom_use_case_of_bag": use_case,
        })
        lead.insert(ignore_permissions=True)

        if image_base:
            file_name = f"{lead.name}_sample.jpg"
            file_doc = frappe.get_doc(
                {
                    "doctype": "File",
                    "file_name": file_name,
                    "attached_to_doctype": "Lead",
                    "attached_to_name": lead.name,
                    "content": base64.b64decode(image_base),
                    "is_private": 0,
                }
            )
            file_doc.save(ignore_permissions=True)

        frappe.db.commit()
        return {"status": "success", "lead_name": lead.name}

    except Exception as e:
        frappe.log_error(frappe.get_traceback(), "Lead API Error")
        return {"status": "error", "message": str(e)}
