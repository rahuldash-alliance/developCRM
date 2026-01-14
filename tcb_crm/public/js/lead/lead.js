frappe.ui.form.on("Lead", {
    custom_name: function (frm) {
        if (frm.doc.custom_name) {
            frappe.db.get_doc('Contact', frm.doc.custom_name).then(contact => {
                if (contact.custom_company_ && !frm.doc.custom_customer_company) {
                    frm.set_value('custom_customer_company', contact.custom_company_);
                }
                if (contact.first_name && !frm.doc.first_name) {
                    frm.set_value('first_name', contact.first_name);
                }
                if (contact.last_name && !frm.doc.last_name) {
                    frm.set_value('last_name', contact.last_name);
                }
                if (contact.middle_name && !frm.doc.middle_name) {
                    frm.set_value('middle_name', contact.middle_name);
                }
                if (contact.email_id && !frm.doc.email_id) {
                    frm.set_value('email_id', contact.email_id);
                }
                
                if(contact.mobile_no && !contact.phone){
                    frm.set_value('phone', contact.mobile_no);
                }
                else if((!contact.mobile_no && contact.phone) || (contact.mobile_no && contact.phone)){
                    frm.set_value('phone', contact.phone);
                }
                else{
                    frm.set_value('phone', "");
                }

                // if (contact.phone && !frm.doc.phone) {
                //     frm.set_value('phone', contact.phone);
                // }
                // if (contact.mobile_no && !frm.doc.mobile_no) {
                //     frm.set_value('mobile_no', contact.mobile_no);
                // }
                if (contact.salutation && !frm.doc.salutation) {
                    frm.set_value('salutation', contact.salutation);
                }
                if (contact.gender && !frm.doc.gender) {
                    frm.set_value('gender', contact.gender);
                }
                if (contact.designation && !frm.doc.job_title) {
                    frm.set_value('job_title', contact.designation);
                }
                if (contact.address && !frm.doc.address) {
                    frm.set_value('address', contact.address);
                }
                if (contact.company_name && !frm.doc.company_name) {
                    frm.set_value('company_name', contact.company_name);
                }
            });
        }
    },

    onload: function (frm) {
        setup_cascading_filters(frm);

    },

    refresh: function (frm) {
        if (frm.fields_dict.custom_name) {
            frm.fields_dict.custom_name.new_doc = function () {
                if (frm.doc.custom_customer_type_) {
                    localStorage.setItem("custom_customer_type_", frm.doc.custom_customer_type_);
                }
                if (frm.doc.custom_name) {
                    localStorage.setItem("custom_name", frm.doc.custom_name);
                }
                frappe.new_doc("Contact");
            };
           
        }
        setup_cascading_filters(frm);

        manage_lead_buttons(frm);
    },
    
    workflow_state: function(frm) {
        manage_lead_buttons(frm);
    },

    custom_customer_type_: function (frm) {
        handle_custom_customer_type_change(frm);
    },

});

function setup_cascading_filters(frm) {
    if (frm.doc.custom_customer_type_) {
        set_subsource_filter(frm);
    }
}

function handle_custom_customer_type_change(frm) {
    frm.set_value('custom_name', '');

    if (frm.doc.custom_customer_type_) {
        set_subsource_filter(frm);
    } else {
        clear_all_filters(frm);
    }

    frm.refresh_field('custom_name');
}

function set_subsource_filter(frm) {
    frm.set_query('custom_name', function () {
        return {
            filters: {
                'custom_customer_type_': frm.doc.custom_customer_type_
            }
        };
    });
}

function clear_all_filters(frm) {
    frm.set_query('custom_name', function () {
        return {};
    });
}

function manage_lead_buttons(frm) {
    setTimeout(() => {
        frm.remove_custom_button("Prospect", "Create");
        frm.remove_custom_button("Customer", "Create");
        frm.remove_custom_button("Opportunity", "Create");
        frm.remove_custom_button("Quotation", "Create");
        frm.remove_custom_button("Add to Prospect", "Action");
        
        
        if (frm.doc.workflow_state === "Approved") {
            
            frm.add_custom_button(__("Opportunity"), function () {
                frappe.model.open_mapped_doc({
                    method: "erpnext.crm.doctype.lead.lead.make_opportunity",
                    frm: frm,
                });
            }, __("Create"));
            
        } 
    }, 300); 
}
