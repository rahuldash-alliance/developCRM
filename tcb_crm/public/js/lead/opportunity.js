frappe.ui.form.on("Opportunity", {
    onload: function (frm) {
        try {
            let lead_doc = frappe.get_doc("Lead", frm.doc.party_name);
            if (lead_doc.custom_incoming_sample_specification && frm.doc.custom_new_incoming_sample_specification.length === 0) {
                lead_doc.custom_incoming_sample_specification.forEach(item => {
                    let new_row = frm.add_child('custom_new_incoming_sample_specification');
                    for (let key in item) {
                        new_row[key] = item[key];
                    }
                });
                frm.refresh_field('custom_new_incoming_sample_specification');
            }
        } catch (error) {
            console.error("Error in onload:", error);
            // frappe.show_alert({
            //     message: __('Error loading incoming samples from Lead'),
            //     indicator: 'red'
            // }, 5);
        }
    },

    refresh: function (frm) {


        // Remove default buttons first
        setTimeout(() => {
            
            setup_cascading_filters(frm);

            frm.page.remove_inner_button('Quotation', 'Create');
            frm.page.remove_inner_button('Supplier Quotation', 'Create');
            frm.page.remove_inner_button('Customer', 'Create');
            frm.page.remove_inner_button('Request For Quotation', 'Create');


            let has_want_to_create_product = false;
            if (frm.doc.custom_manufacturing_ && frm.doc.custom_manufacturing_.length > 0) {
                has_want_to_create_product = frm.doc.custom_manufacturing_.some(row => row.want_to_create_product_ === 1);
            }
            if (frm.doc.docstatus === 0 && has_want_to_create_product) {

                // Add Quotation button
                frm.add_custom_button(__("Quotation"), function () {
                    frappe.model.open_mapped_doc({
                        method: "erpnext.crm.doctype.opportunity.opportunity.make_quotation",
                        frm: frm,
                    });
                }, __("Create"));

                // Add Request For Sample button
                frm.add_custom_button(__('Request For Sample'), function () {
                    let recipient = frm.doc.custom_plant_user;

                    if (!recipient) {
                        frappe.msgprint(__('Please set Contact Email or Customer Email first'));
                        return;
                    }

                    let email_subject = `Request for Sample - ${frm.doc.name}`;
                    let email_content = `
                    <p>Dear ${frm.doc.party_name || 'Customer'},</p>
                    <p>We would like to request a sample for the following opportunity:</p>
                    <table style="width: 100%; border-collapse: collapse; margin: 20px 0;">
                        <tr>
                            <td style="padding: 8px; border: 1px solid #ddd; background-color: #f9f9f9; font-weight: bold;">Opportunity</td>
                            <td style="padding: 8px; border: 1px solid #ddd;">${frm.doc.name}</td>
                        </tr>
                        <tr>
                            <td style="padding: 8px; border: 1px solid #ddd; background-color: #f9f9f9; font-weight: bold;">Customer</td>
                            <td style="padding: 8px; border: 1px solid #ddd;">${frm.doc.party_name || 'N/A'}</td>
                        </tr>
                        <tr>
                            <td style="padding: 8px; border: 1px solid #ddd; background-color: #f9f9f9; font-weight: bold;">Expected Closing</td>
                            <td style="padding: 8px; border: 1px solid #ddd;">${frappe.format(frm.doc.expected_closing, { fieldtype: 'Date' }) || 'N/A'}</td>
                        </tr>
                        <tr>
                            <td style="padding: 8px; border: 1px solid #ddd; background-color: #f9f9f9; font-weight: bold;">Opportunity Amount</td>
                            <td style="padding: 8px; border: 1px solid #ddd;">${frappe.format(frm.doc.opportunity_amount, { fieldtype: 'Currency' }) || 'N/A'}</td>
                        </tr>
                    </table>
                    <p>Please provide the sample at your earliest convenience.</p>
                    <p>We look forward to your response.</p>
                    <p>Best regards,<br/>
                    ${frappe.session.user_fullname}<br/>
                    ${frappe.boot.user.email}</p>
                `;

                    new frappe.views.CommunicationComposer({
                        doc: frm.doc,
                        frm: frm,
                        subject: email_subject,
                        recipients: recipient,
                        attach_document_print: false,
                        message: email_content,
                        real_name: frappe.session.user_fullname
                    });
                }, __('Create'));

            } else {
                if (frm.doc.docstatus !== 0) {
                    console.log("   Reason: Document is not in Draft state");
                }
                if (!has_want_to_create_product) {
                    console.log("   Reason: No 'Want to Create Product' checkbox is checked in Manufacturing Sample");
                }
            }
        }, 500);

        frm.trigger("refresh_move_to_manufacture_button")

        frm.set_query("custom_plant_user_country", ()=>{
            return {
                    "filters": {
                                "code": ["in", ["us", "in"]]
                                }       
                }
        });

        // frm.set_query("customer_address", ()=>{
        //     return {
        //             "filters": {
        //                         "address_type": "Shipping",
        //                         "disabled": 0
        //                     }
        //         }
        // });

        // frm.get_field("customer_address").set_custom_query(()=>{
        //     return {
        //         query: "tcb_crm.doc_events.opportunity.get_shipping_address",
        //         filters: {
        //             lead: frm.doc.party_name,
        //         },
        //     };
        // })

        if (frm.doc.party_name) {
            frm.set_query("customer_address", function () {
                return {
                    query: "tcb_crm.doc_events.opportunity.get_shipping_address",
                    filters: {
                        lead: frm.doc.party_name,
                    },
                };
            });
        }
    },

    refresh_move_to_manufacture_button: (frm)=>{
        let custom_button = frm.fields_dict['custom_new_incoming_sample_specification'].grid.add_custom_button('Move to Manufacturing', function () {
            let selected = frm.fields_dict['custom_new_incoming_sample_specification'].grid.get_selected();

            if (selected.length === 0) {
                frappe.msgprint(__('Please select at least one row first'));
                return;
            }

            let row_count = 0;
            let errors = [];

            selected.forEach(function (selected_row, index) {
                try {
                    let row_data = frappe.get_doc("Incoming Sample", selected_row);

                    if (!row_data) {
                        errors.push(`Row ${index + 1}: Could not fetch incoming sample data`);
                        return;
                    }

                    let manufacturing_row = frm.add_child('custom_manufacturing_');

                    for (let key in row_data) {
                        if (!['name', 'doctype', 'parent', 'parenttype', 'parentfield', 'idx', 'creation', 'modified', 'modified_by', 'owner'].includes(key)) {
                            if (key === 'incoming_sample_id') {
                                manufacturing_row.incoming_sample_specification = row_data.name;
                            } else if (key === 'bag_weight_grms') {
                                manufacturing_row.bag_weight_grms = row_data[key];
                            }
                            else {
                                manufacturing_row[key] = row_data[key];
                            }
                        }
                    }
                    row_count++;
                    console.log(`Row ${index + 1}: Prepared ${row_data.incoming_sample_id} for manufacturing`);

                } catch (err) {
                    console.error(`Error processing row ${index + 1}:`, err);
                    errors.push(`Row ${index + 1}: ${err.message}`);
                }
            });

            // Refresh the field
            frm.refresh_field('custom_manufacturing_');

            if (errors.length > 0) {
                frappe.msgprint({
                    title: __('Completed with Errors'),
                    message: ` Successfully prepared: ${row_count} row(s)<br><br> Errors:<br>${errors.join('<br>')}`,
                    indicator: 'orange'
                });
            }

            if (row_count > 0) {
                frm.save().then(() => {
                    console.log(" Document saved - Unique IDs generated!");

                    let latest_rows = frm.doc.custom_manufacturing_.slice(-row_count);
                    latest_rows.forEach((row, idx) => {
                        console.log(`Row ${idx + 1}: ${row.manufacturing_sample_id}`);
                    });
                    setTimeout(() => {
                        let calculated_count = 0;

                        frm.doc.custom_manufacturing_.forEach(function (row, index) {
                            if (row.length && row.length > 0) {
                                let cdt = 'Manufacturing Sample';
                                let cdn = row.name;
                                let local_row = locals[cdt][cdn];

                                if (local_row) {
                                    try {
                                        cur_frm.script_manager.trigger('length', cdt, cdn);
                                        calculated_count++;
                                    } catch (err) {
                                        console.error(` Error calculating row ${index + 1}:`, err);
                                    }
                                }
                            }
                        });

                        console.log(`Total calculations triggered: ${calculated_count}`);

                        setTimeout(() => {
                            frm.refresh_field('custom_manufacturing_');
                        }, 500);

                    }, 1000);

                    setTimeout(() => {
                        let $manufacturing_tab = $('[data-fieldname="custom_manufacturing_"]')
                            .closest('.form-section')
                            .prevAll('.form-tab-container')
                            .first()
                            .find('.nav-link');

                        if ($manufacturing_tab.length > 0) {
                            $manufacturing_tab.trigger('click');
                        } else {
                            $('.nav-link').filter(function () {
                                return $(this).text().trim() === 'Manufacturing Sample';
                            }).trigger('click');
                        }

                        frm.scroll_to_field('custom_manufacturing_');
                    }, 1500);
                }).catch((err) => {
                    console.error(" Error saving document:", err);
                });
            }
        });
        if(frm.doc.customer_address){
            $(custom_button).hide();
            frm.fields_dict['custom_new_incoming_sample_specification'].grid.wrapper.on('click', '.grid-row-check, .grid-row', function () {
                setTimeout(function () {
                    let selected_rows = frm.fields_dict['custom_new_incoming_sample_specification'].grid.get_selected();
                    if ((selected_rows.length > 0) && (frm.doc.customer_address)) {
                        $(custom_button).show();
                    } else {
                        $(custom_button).hide();
                    }
                }, 20);
            });
        }
        else{
            $(custom_button).hide();
        }
    },

    customer_address: (frm)=>{
        frm.trigger("refresh_move_to_manufacture_button")
    },

    custom_plant_user_country: function (frm) {
        handle_custom_plant_user_country(frm);
    }
});

frappe.ui.form.on('Manufacturing Sample', {
    custom_manufacturing__add: function (frm, cdt, cdn) {
        let row = locals[cdt][cdn];

        if (!row.manufacturing_sample_id) {
            frappe.call({
                method: 'tcb_crm.doc_events.opportunity.generate_manufacturing_sample_id',
                callback: function (r) {
                    if (r.message) {
                        frappe.model.set_value(cdt, cdn, 'manufacturing_sample_id', r.message);
                    } else {
                        frappe.show_alert({
                            message: __('Failed to generate Manufacturing Sample ID'),
                            indicator: 'red'
                        }, 5);
                    }
                },
                error: function (err) {
                    console.error("Error generating Manufacturing Sample ID:", err);
                    frappe.msgprint(__('Error generating Manufacturing Sample ID. Please try again.'));
                }
            });
        }
    },

    form_render: function (frm, cdt, cdn) {
        console.log("Form render triggered");
        setTimeout(function () {
            updateIncomingSampleDisplay(frm, cdt, cdn);
        }, 500);
    },

    incoming_sample_specification: function (frm, cdt, cdn) {
        console.log("Incoming sample specification changed");
        updateIncomingSampleDisplay(frm, cdt, cdn);
    }
});

function setup_cascading_filters(frm) {
    if (frm.doc.custom_plant_user_country) {
        set_subsource_filter(frm);
    }
}

function handle_custom_plant_user_country(frm) {
    frm.set_value('custom_plant_user', '');

    if (frm.doc.custom_plant_user_country) {
        set_subsource_filter(frm);
    } else {
        clear_all_filters(frm);
    }

    frm.refresh_field('custom_name');
}

function set_subsource_filter(frm) {
    frm.set_query('custom_plant_user', function () {
        return {
            filters: {
                'plant_country': frm.doc.custom_plant_user_country
            }
        };
    });
}

function clear_all_filters(frm) {
    frm.set_query('custom_plant_user', function () {
        return {};
    });
}

function updateIncomingSampleDisplay(frm, cdt, cdn) {
    let row = locals[cdt][cdn];

    console.log("Row data:", row);
    console.log("Incoming Sample Specification field:", row.incoming_sample_specification);

    if (row.incoming_sample_specification && row.incoming_sample_specification !== '--None--') {
        console.log("Fetching data for:", row.incoming_sample_specification);

        frappe.call({
            method: 'tcb_crm.doc_events.opportunity.get_incoming_sample_details',
            args: {
                sample_id: row.incoming_sample_specification
            },
            callback: function (r) {
                console.log("Response:", r);

                if (r && r.message) {
                    let incoming_sample_doc = r.message;
                    console.log("Building HTML with data:", incoming_sample_doc);

                    let html_content = `
                        <div style="padding: 15px; border: 1px solid #d1d8dd; border-radius: 6px; background: #ffffff; margin: 10px 0; box-shadow: 0 1px 3px rgba(0,0,0,0.1);">
                            <h5 style="margin-bottom: 15px; color: #36414c; font-size: 16px; border-bottom: 2px solid #4CAF50; padding-bottom: 8px;">Incoming Sample Information</h5>
                            <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 12px;">
                    `;

                    let field_count = 0;

                    for (let key in incoming_sample_doc) {
                        let value = incoming_sample_doc[key];

                        if (value !== null && value !== undefined && value !== '' && value !== 0 && value !== '0' && value !== '--None--' && value !== 'null') {
                            let field_label = key.replace(/_/g, ' ').replace(/\b\w/g, l => l.toUpperCase());

                            html_content += `
                                <div style="padding: 12px; border: 1px solid #e8e8e8; border-radius: 6px; background: linear-gradient(to bottom, #ffffff, #f8f9fa);">
                                    <div style="font-weight: 600; color: #2c3e50; margin-bottom: 6px; font-size: 12px; text-transform: uppercase; letter-spacing: 0.5px;">${field_label}</div>
                                    <div style="color: #34495e; font-size: 14px; font-weight: 500;">${value}</div>
                                </div>
                            `;
                            field_count++;
                        }
                    }

                    if (field_count === 0) {
                        html_content += `<div style="grid-column: 1 / -1; text-align: center; color: #999; padding: 30px;">No data available</div>`;
                    }

                    html_content += `
                            </div>
                            <div style="margin-top: 10px; padding-top: 10px; border-top: 1px solid #e8e8e8; text-align: right; font-size: 11px; color: #999;">
                                Total Fields: ${field_count}
                            </div>
                        </div>
                    `;

                    console.log("HTML Content generated, field count:", field_count);

                    var df = frappe.meta.get_docfield(cdt, 'incoming_sample_display', row.name);
                    if (df) {
                        df.options = html_content;
                        console.log("HTML field updated successfully");
                    }

                    setTimeout(function () {
                        let grid = frm.fields_dict.custom_manufacturing_.grid;
                        let current_row = grid.grid_rows.find(gr => gr.doc.name === row.name);

                        if (current_row) {
                            let $html_field = current_row.wrapper.find('[data-fieldname="incoming_sample_display"]');

                            if ($html_field.length > 0) {
                                $html_field.html(html_content);
                                console.log("DOM updated directly - SUCCESS!");
                            } else {
                                console.error("HTML field not found in row wrapper");
                            }
                        } else {
                            console.error("Could not find current grid row");
                        }
                    }, 100);

                } else {
                    console.error("No data in response");
                }
            },
            error: function (err) {
                console.error("Error fetching Incoming Sample:", err);
                frappe.show_alert({
                    message: __('Error fetching Incoming Sample details'),
                    indicator: 'red'
                }, 5);
            }
        });
    } else {
        console.log("No incoming sample specification selected");

        let placeholder_html = `
            <div style="padding: 20px; border: 1px solid #ffc107; border-radius: 6px; background: #fff3cd; margin: 10px 0; color: #856404; text-align: center;">
                <strong>⚠️ Please select an Incoming Sample Specification to view details.</strong>
            </div>
        `;

        var df = frappe.meta.get_docfield(cdt, 'incoming_sample_display', row.name);
        if (df) {
            df.options = placeholder_html;
        }

        setTimeout(function () {
            let grid = frm.fields_dict.custom_manufacturing_.grid;
            let current_row = grid.grid_rows.find(gr => gr.doc.name === row.name);

            if (current_row) {
                let $html_field = current_row.wrapper.find('[data-fieldname="incoming_sample_display"]');
                if ($html_field.length > 0) {
                    $html_field.html(placeholder_html);
                }
            }
        }, 100);
    }
}


// frappe.ui.form.on("Opportunity Item", {
//     freight: function (frm, cdt, cdn) {
//         let row = locals[cdt][cdn];
//         if (!row.freight) return;
//         frappe.db.get_doc("Freight Master", row.freight)
//             .then(freight_doc => {
//                 if (!freight_doc.container_price && freight_doc.delivery_type == 'International') {
//                     frappe.msgprint('Container Price is missing in this Freight Master!')
//                     return;
//                 }
//                 else if (!freight_doc.charges_per_truck && freight_doc.delivery_type == 'Domestic') {
//                     frappe.msgprint('Charges Per Truck is missing in this Freight Master!')
//                     return;
//                 }
//                 else {
//                     let charges_domestic_or_international = freight_doc.delivery_type == 'Domestic' ? freight_doc.charges_per_truck : freight_doc.container_price
//                     frappe.call({
//                         method: "frappe.client.get",
//                         args: {
//                             doctype: "Item",
//                             name: row.item_code
//                         },
//                         callback: function (r) {
//                             if (r.message) {
//                                 const item_doc = r.message;
//                                 console.log(item_doc);
//                                 if (item_doc.custom_per_truck_pallets_count && item_doc.custom_per_pallet_bags_count) {
//                                     let bag_capacity_of_container = item_doc.custom_per_truck_pallets_count * item_doc.custom_per_pallet_bags_count
//                                     let per_bag_freight_charge = charges_domestic_or_international / (bag_capacity_of_container || 1)
//                                     if (per_bag_freight_charge) {
//                                         frappe.model.set_value(cdt, cdn, 'rate', row.rate + per_bag_freight_charge);
//                                     }
//                                 }
//                                 else {
//                                     frappe.msgprint(`Please enter "Per Pallet Bags Count" and "Per Truck/Container Pallets Count" in Item: ${row.item_code}`);
//                                 }
//                             }
//                         }
//                     });
//                 }
//             })
//             .catch(error => {
//                 console.error("Error fetching document:", error);
//             });
//     },
// });
