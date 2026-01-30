// Copyright (c) 2026, Shivam and contributors
// For license information, please see license.txt

frappe.query_reports["Customer Quotation History"] = {
    "filters": [
        {
            "fieldname": "contact",
            "label": __("Contact"),
            "fieldtype": "Link",
            "options": "Contact",
            "reqd": 1,
            "on_change": function (query_report) {
                query_report.refresh();
            }
        }
    ],
    "onload": function (report) {
        if (frappe.route_options && frappe.route_options.contact) {
            report.set_filter_value("contact", frappe.route_options.contact);
            frappe.route_options.contact = null;
            report.refresh();
        }
    }
};
