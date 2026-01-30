// Copyright (c) 2026, Shivam and contributors
// For license information, please see license.txt

frappe.query_reports["Quotation Specification History"] = {
    "filters": [
        {
            "fieldname": "quotation",
            "label": __("Quotation"),
            "fieldtype": "Link",
            "options": "Quotation",
            "reqd": 1,
            "on_change": function (query_report) {
                query_report.refresh();
            }
        },
        {
            "fieldname": "tolerance",
            "label": __("Tolerance %"),
            "fieldtype": "Percent",
            "default": 5,
            "reqd": 1
        }
    ]
};
