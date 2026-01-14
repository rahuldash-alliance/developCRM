frappe.ui.form.on('Incoming Sample', {
    width(frm, cdt, cdn) {
        calculate_bag_volume(frm, cdt, cdn);
    },
    length(frm, cdt, cdn) {
        calculate_bag_volume(frm, cdt, cdn);
    },
    top_patch(frm, cdt, cdn) {
        calculate_bag_volume(frm, cdt, cdn);
    },
    bottom_patch(frm, cdt, cdn) {
        calculate_bag_volume(frm, cdt, cdn);
    },
    bag_type(frm, cdt, cdn) {
        calculate_bag_volume(frm, cdt, cdn);
    },
    valve_or_open_mouth(frm, cdt, cdn) {
        calculate_bag_volume(frm, cdt, cdn);
    },
    gusset(frm, cdt, cdn) {
        calculate_bag_volume(frm, cdt, cdn);
    },
    form_render: function(frm, cdt, cdn) {
        console.log("Incoming Sample form_render triggered");
        
        let grid_fieldname = null;
        if (frm.doctype === 'Opportunity') {
            grid_fieldname = 'custom_new_incoming_sample_specification';
        } else if (frm.doctype === 'Lead') {
            grid_fieldname = 'custom_incoming_sample_specification';
        }
        
        if (grid_fieldname) {
            setTimeout(function() {
                let grid = frm.fields_dict[grid_fieldname];
                if (!grid || !grid.grid) return;
                
                let grid_row = grid.grid.grid_rows_by_docname[cdn];
                
                if (grid_row && grid_row.grid_form) {
                    let $form = grid_row.grid_form.wrapper;
                    
                    if ($form.find('.btn-save-parent').length > 0) {
                        console.log("Button already exists");
                        return;
                    }
                    
                    let $title_row = $form.find('.grid-form-heading').first();
                    
                    if ($title_row.length === 0) {
                        $title_row = $form.find('.form-clickable-section').first();
                    }
                    
                    console.log("Title row found:", $title_row.length);
                    
                    let $save_btn = $('<button>')
                        .addClass('btn btn-success btn-xs btn-save-parent')
                        .attr('type', 'button')
                        .html('Save')
                        .css({
                            'margin-left': '5px',
                            'margin-right': '5px',
                            'padding': '6px'
                        })
                        .on('click', function(e) {
                            e.preventDefault();
                            e.stopPropagation();
                            
                            frm.save().then(() => {
                                console.log("saved!");
                                // frappe.show_alert({
                                //     message: __('Saved!'),
                                //     indicator: 'green'
                                // }, 2);
                            }).catch((err) => {
                                frappe.msgprint({
                                    title: __('Error'),
                                    message: err.message,
                                    indicator: 'red'
                                });
                            });
                        });
                    
                    let $btn_area = $title_row.find('.row-actions, .grid-buttons, .btn-group-actions').first();
                    
                    if ($btn_area.length > 0) {
                        let $dropdown_btn = $btn_area.find('.btn-group > .dropdown-toggle').first();
                        if ($dropdown_btn.length > 0) {
                            $save_btn.insertBefore($dropdown_btn.parent());
                        } else {
                            $btn_area.append($save_btn);
                        }
                        console.log("Button added to action area");
                    } else {
                        $title_row.append($save_btn);
                        console.log("Button added to title row");
                    }
                    
                } else {
                    console.error("Grid form not found");
                }
            }, 200);
        }
    },
    
    before_incoming_sample_add: function(frm, cdt, cdn) {
        generate_incoming_sample_id_instantly(frm, cdt, cdn);
    }
});

function generate_incoming_sample_id_instantly(frm, cdt, cdn) {
    let row = locals[cdt][cdn];
    
    if (!row.incoming_sample_id) {
        console.log("Generating Incoming Sample ID...");
        
        let grid_fieldname = null;
        if (frm.doctype === 'Opportunity') {
            grid_fieldname = 'custom_new_incoming_sample_specification';
        } else if (frm.doctype === 'Lead') {
            grid_fieldname = 'custom_incoming_sample_specification';
        }
        
        if (!grid_fieldname) return;
        
        let existing_rows = frm.doc[grid_fieldname] || [];
        let existing_ids = existing_rows
            .filter(r => r.incoming_sample_id && r.incoming_sample_id.startsWith('INC-'))
            .map(r => r.incoming_sample_id);
        
        let max_num = 0;
        existing_ids.forEach(id => {
            let num = parseInt(id.replace('INC-', ''));
            if (!isNaN(num) && num > max_num) {
                max_num = num;
            }
        });
        
        let new_num = max_num + 1;
        let new_id = `INC-${String(new_num).padStart(5, '0')}`;
        
        while (existing_ids.includes(new_id)) {
            new_num++;
            new_id = `INC-${String(new_num).padStart(5, '0')}`;
        }
        
        frappe.model.set_value(cdt, cdn, 'incoming_sample_id', new_id);
        console.log(`Generated Incoming Sample ID: ${new_id}`);
    }
}

$(document).on('click', '[data-fieldname="custom_new_incoming_sample_specification"] .grid-duplicate-row, [data-fieldname="custom_incoming_sample_specification"] .grid-duplicate-row', function() {
    setTimeout(function() {
        let frm = cur_frm;
        if (!frm) return;
        
        let grid_fieldname = null;
        if (frm.doctype === 'Opportunity') {
            grid_fieldname = 'custom_new_incoming_sample_specification';
        } else if (frm.doctype === 'Lead') {
            grid_fieldname = 'custom_incoming_sample_specification';
        }
        
        if (!grid_fieldname) return;
        
        let grid = frm.fields_dict[grid_fieldname].grid;
        let rows = frm.doc[grid_fieldname] || [];
        
        // Find the last added row (the duplicated one)
        if (rows.length > 0) {
            let last_row = rows[rows.length - 1];
            generate_incoming_sample_id_instantly(frm, 'Incoming Sample', last_row.name);
        }
    }, 100);
});

function calculate_bag_volume(frm, cdt, cdn) {
    let row = locals[cdt][cdn];

    const width     = parseFloat(row.width) || 0;
    const length    = parseFloat(row.length) || 0;
    const top_patch = parseFloat(row.top_patch) || 0;
    const bottom_patch    = parseFloat(row.bottom_patch) || 0;
    const gusset    = parseFloat(row.gusset) || 0;

    let bag_volume = 0;

    if ((row.bag_type=="Back Seam" || row.bag_type=="Circular") &&
        row.valve_or_open_mouth =="Valve" && width && length && bottom_patch) {
        bag_volume = width * width * ((length * 0.2452) + (0.3273 * bottom_patch) - (0.1121 * width)) / 1000000;
    }

    if ((row.bag_type=="Back Seam" || row.bag_type=="Circular") &&
        row.valve_or_open_mouth =="Open Mouth" && width && length && bottom_patch) {
        bag_volume = width * width * ((length * 0.24) + (0.17 * bottom_patch) - (0.1 * width)) / 1000000;
    }

    if ((row.bag_type=="Stitched" || row.bag_type=="Back Seam with Stitch") &&
        row.valve_or_open_mouth =="Open Mouth" && width && length) {
        bag_volume = width * width * ((length * 0.3079) - (0.1508 * width) - 0.1593) / 1000000;
    }

    if ((row.bag_type=="Stitched" || row.bag_type=="Back Seam with Stitch") &&
        row.valve_or_open_mouth =="Valve" && width && length) {
        bag_volume = width * width * ((length * 0.2355) - (0.088 * width)) / 1000000;
    }

    if (row.bag_type === "Stitched with Gusset" && row.valve_or_open_mouth === "Open Mouth" && length && (width+gusset)) {
        bag_volume = ((width + gusset) * (width + gusset)) *
            (((0.3079 * length) - (0.1723 * gusset) - (0.1508 * width) - 0.1593)) / 1000000;
    }

    if (row.bag_type === "Stitched with Gusset" && row.valve_or_open_mouth === "Valve" && length && (width+gusset)) {
        bag_volume = ((width + gusset) * (width + gusset)) *
            ((0.2355 * length) - (0.036 * gusset) - (0.088 * width)) / 1000000;
    }

    frappe.model.set_value(cdt, cdn, "bag_volume", bag_volume.toFixed(4));
    frm.refresh_field("custom_incoming_sample_specification");

}

