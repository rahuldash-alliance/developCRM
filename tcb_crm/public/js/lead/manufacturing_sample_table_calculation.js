frappe.ui.form.on('Manufacturing Sample', {
    form_render: function(frm, cdt, cdn) {
        console.log("Manufacturing Sample form_render triggered");
        
        setTimeout(function() {
            let grid = frm.fields_dict['custom_manufacturing_'];
            if (!grid || !grid.grid) return;
            
            let grid_row = grid.grid.grid_rows_by_docname[cdn];
            
            if (grid_row && grid_row.grid_form) {
                let $form = grid_row.grid_form.wrapper;
                
                if ($form.find('.btn-save-parent').length > 0) {
                    console.log("Button already exists");
                    return;
                }
                
                // Find title row with action buttons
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
                            console.log("Saved!");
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
    },
    length: function (frm, cdt, cdn) { calculate_row_values(frm, cdt, cdn); },
    width: function (frm, cdt, cdn) { calculate_row_values(frm, cdt, cdn); },

    top_patch: function (frm, cdt, cdn) { calculate_row_values(frm, cdt, cdn); },
    bottom_patch: function (frm, cdt, cdn) { calculate_row_values(frm, cdt, cdn); },

    valve_depth: function (frm, cdt, cdn) { calculate_row_values(frm, cdt, cdn); },
    lamination_gsm: function (frm, cdt, cdn) { calculate_row_values(frm, cdt, cdn); },

    first_ply_gsm: function (frm, cdt, cdn) { calculate_row_values(frm, cdt, cdn); },
    second_ply_gsm: function (frm, cdt, cdn) { calculate_row_values(frm, cdt, cdn); },
    third_ply_gsm: function (frm, cdt, cdn) { calculate_row_values(frm, cdt, cdn); },
    fourth_ply_gsm: function (frm, cdt, cdn) { calculate_row_values(frm, cdt, cdn); },
    mb_bopp_gsm: function (frm, cdt, cdn) { calculate_row_values(frm, cdt, cdn); },

    valve_or_open_mouth: function (frm, cdt, cdn) { calculate_row_values(frm, cdt, cdn); },
    valve_type: function (frm, cdt, cdn) { calculate_row_values(frm, cdt, cdn); },
    bag_material: function (frm, cdt, cdn) { calculate_row_values(frm, cdt, cdn); },

    extended_valve: function (frm, cdt, cdn) { calculate_row_values(frm, cdt, cdn); },
    bopp_micron: function (frm, cdt, cdn) { calculate_row_values(frm, cdt, cdn); },
    gusset: function (frm, cdt, cdn) { calculate_row_values(frm, cdt, cdn); },
    stitch_single_fold_mm: function (frm, cdt, cdn) { calculate_row_values(frm, cdt, cdn); },

    number_of_ply: function (frm, cdt, cdn) { calculate_row_values(frm, cdt, cdn); },

    bag_overlap: function (frm, cdt, cdn) { calculate_row_values(frm, cdt, cdn); },
    backseam_bag_overlap: function (frm, cdt, cdn) { calculate_row_values(frm, cdt, cdn); },

    markup_for_cut_length: function (frm, cdt, cdn) { calculate_row_values(frm, cdt, cdn); },
    markup_for_flat_fabric_width: function (frm, cdt, cdn) { calculate_row_values(frm, cdt, cdn); },
    markup_for_length_patch_top: function (frm, cdt, cdn) { calculate_row_values(frm, cdt, cdn); },
    markup_for_top_patch_fabric_width: function (frm, cdt, cdn) { calculate_row_values(frm, cdt, cdn); },
    markup_for_bottom_patch_fabric_width: function (frm, cdt, cdn) { calculate_row_values(frm, cdt, cdn); },
    markup_for_bottom_patch_fabric_length: function (frm, cdt, cdn) { calculate_row_values(frm, cdt, cdn); },


    markup_for_length_of_valve: function (frm, cdt, cdn) { calculate_row_values(frm, cdt, cdn); },
    markup_for_second_ply_area: function (frm, cdt, cdn) { calculate_row_values(frm, cdt, cdn); },
    markup_for_third_ply_area: function (frm, cdt, cdn) { calculate_row_values(frm, cdt, cdn); },
    markup_for_fourth_ply_area: function (frm, cdt, cdn) { calculate_row_values(frm, cdt, cdn); },
    markup_for_bopp_weight: function (frm, cdt, cdn) { calculate_row_values(frm, cdt, cdn); },
    markup_for_polymer_weight: function (frm, cdt, cdn) { calculate_row_values(frm, cdt, cdn); },
    markup_for_yarn: function (frm, cdt, cdn) { calculate_row_values(frm, cdt, cdn); },




    glue_weight: function (frm, cdt, cdn) { calculate_row_values(frm, cdt, cdn); },
    bag_type: function (frm, cdt, cdn) { calculate_row_values(frm, cdt, cdn); },
    fabric_area: function (frm, cdt, cdn) { calculate_row_values(frm, cdt, cdn); },
    valve_area: function (frm, cdt, cdn) { calculate_row_values(frm, cdt, cdn); },
    polymer_weight: function (frm, cdt, cdn) { calculate_row_values(frm, cdt, cdn); },


});

/**
 * Main calculation function for manufacturing values
 * @param {Object} frm - Form object
 * @param {string} cdt - Child doctype
 * @param {string} cdn - Child docname
 */
function calculate_row_values(frm, cdt, cdn) {
    let row = locals[cdt][cdn];

    const pocket = 0;
    if(row.valve_type === "Pocket"){
        const pocket = row.top_patch / 2 + 10;
    }
    frappe.model.set_value(cdt, cdn, 'pocket', pocket.toFixed(2) || 0);
    frm.refresh_field('pocket');

    const inputs = {
        length: row.length || 0,
        width: row.width || 0,

        top_patch: row.top_patch || 0,
        bottom_patch: row.bottom_patch || 0,


        valve_depth: row.valve_depth || 0,
        lamination_gsm: row.lamination_gsm || 0,


        first_ply_gsm: row.first_ply_gsm || 0,
        second_ply_gsm: row.second_ply_gsm || 0,
        third_ply_gsm: row.third_ply_gsm || 0,
        fourth_ply_gsm: row.fourth_ply_gsm || 0,
        mb_bopp_gsm: row.mb_bopp_gsm || 0,

        valve_or_open_mouth: row.valve_or_open_mouth || "",
        valve_type: row.valve_type || "",
        bag_material: row.bag_material || "",

        extended_valve: row.extended_valve || 0,
        pocket: pocket || 0,
        bopp_micron: row.bopp_micron || 0,
        gusset: row.gusset || 0,
        stitch_single_fold_mm: row.stitch_single_fold_mm || 0,

        number_of_ply: row.number_of_ply || "",


        bag_overlap: row.bag_overlap || 0,
        backseam_bag_overlap: row.backseam_bag_overlap || 0,


        markup_for_cut_length: row.markup_for_cut_length || 0,
        markup_for_flat_fabric_width: row.markup_for_flat_fabric_width || 0,
        markup_for_length_patch_top: row.markup_for_length_patch_top || 0,
        markup_for_top_patch_fabric_width: row.markup_for_top_patch_fabric_width || 0,
        markup_for_bottom_patch_fabric_width: row.markup_for_bottom_patch_fabric_width || 0,
        markup_for_bottom_patch_fabric_length: row.markup_for_bottom_patch_fabric_length || 0,


        markup_for_length_of_valve: row.markup_for_length_of_valve || 0,
        markup_for_second_ply_area: row.markup_for_second_ply_area || 0,
        markup_for_third_ply_area: row.markup_for_third_ply_area || 0,
        markup_for_fourth_ply_area: row.markup_for_fourth_ply_area || 0,
        markup_for_bopp_weight: row.markup_for_bopp_weight || 0,
        markup_for_polymer_weight: row.markup_for_polymer_weight || 0,
        markup_for_yarn: row.markup_for_yarn || 0,


        glue_weight: row.glue_weight || 0,
        bag_type: row.bag_type || 0,
        fabric_area: row.fabric_area || 0,
        valve_area: row.valve_area || 0,
        polymer_weight: row.polymer_weight || 0,

    };

    const mb = calculateMainBody(inputs);

    const top = calculateTopPatch(inputs);

    const bottom = calculateBottomPatch(inputs);

    const valve = calculateValve(inputs);

    const flat_fabric_width = inputs.width * 2 + inputs.markup_for_flat_fabric_width;

    let fabric_area = 0;

    if (inputs.bag_type == "Circular") {
        fabric_area = mb.cut_length * inputs.width * 2 / 1000000;
    } else if (inputs.bag_type == "Back Seam") {
        fabric_area = flat_fabric_width * mb.cut_length / 1000000;
    }

    inputs.fabric_area = fabric_area;
    frappe.model.set_value(cdt, cdn, 'fabric_area', fabric_area.toFixed(4) || 0);
    frm.refresh_field('fabric_area');

    const patch_area = (top.length * top.width + bottom.length * bottom.width) / 1000000;
    const bopp_area = fabric_area + patch_area;
    const bopp_weight = inputs.bopp_micron * bopp_area * inputs.markup_for_bopp_weight;
    const second_ply_area = (flat_fabric_width - inputs.markup_for_second_ply_area) * mb.cut_length / 1000000;
    const second_ply_weight = second_ply_area * inputs.second_ply_gsm;

    const valve_area = valve.length_depth * valve.width / 1000000;
    inputs.valve_area = valve_area;
    frappe.model.set_value(cdt, cdn, 'valve_area', valve_area.toFixed(4) || 0);
    frm.refresh_field('valve_area');


    // Calculate total bag weight
    let total_weight = 0;
    if (inputs.bag_type === "Back Seam" && inputs.bag_material === "BOPP" && inputs.number_of_ply === "1") {
        total_weight = parseFloat(mb.wt + top.patch_wt + bottom.patch_wt + valve.mb_wt + bopp_weight + inputs.polymer_weight);
    }
    else if (inputs.bag_type === "Back Seam" && inputs.bag_material === "BOPP" && inputs.number_of_ply === "2") {
        total_weight = parseFloat(mb.wt + top.patch_wt + bottom.patch_wt + valve.mb_wt + bopp_weight + second_ply_weight + inputs.glue_weight + inputs.polymer_weight);
    }
    else if (inputs.bag_type === "Back Seam" && inputs.number_of_ply === "2") {
        total_weight = parseFloat(mb.wt + top.patch_wt + bottom.patch_wt + valve.mb_wt + second_ply_weight + inputs.glue_weight + inputs.polymer_weight);
    }
    else if (inputs.bag_material === "BOPP") {
        total_weight = parseFloat(mb.wt + top.patch_wt + bottom.patch_wt + valve.mb_wt + bopp_weight);
    } else {
        total_weight = parseFloat(mb.wt + top.patch_wt + bottom.patch_wt + valve.mb_wt);
    }

    let bag_volume = 0;

    if ((inputs.bag_type =="Back Seam" || inputs.bag_type=="Circular") &&
        inputs.valve_or_open_mouth =="Valve" && inputs.width && inputs.length && inputs.bottom_patch) {
        bag_volume = inputs.width * inputs.width * ((inputs.length * 0.2452) + (0.3273 * inputs.bottom_patch) - (0.1121 * inputs.width)) / 1000000;
    }

    if ((inputs.bag_type=="Back Seam" || inputs.bag_type=="Circular") &&
        inputs.valve_or_open_mouth =="Open Mouth" && inputs.width && inputs.length && inputs.bottom_patch) {
        bag_volume = inputs.width * inputs.width * ((inputs.length * 0.24) + (0.17 * inputs.bottom_patch) - (0.1 * inputs.width)) / 1000000;
    }

    if ((inputs.bag_type=="Stitched" || inputs.bag_type=="Back Seam with Stitch") &&
        inputs.valve_or_open_mouth =="Open Mouth" && inputs.width && inputs.length) {
        bag_volume = inputs.width * inputs.width * ((inputs.length * 0.3079) - (0.1508 * inputs.width) - 0.1593) / 1000000;
    }

    if ((inputs.bag_type=="Stitched" || inputs.bag_type=="Back Seam with Stitch") &&
        inputs.valve_or_open_mouth =="Valve" && inputs.width && inputs.length) {
        bag_volume = inputs.width * inputs.width * ((inputs.length * 0.2355) - (0.088 * inputs.width)) / 1000000;
    }

    if (inputs.bag_type === "Stitched with Gusset" && inputs.valve_or_open_mouth === "Open Mouth" && inputs.length && (inputs.width+inputs.gusset)) {
        bag_volume = ((inputs.width + inputs.gusset) * (inputs.width + inputs.gusset)) *
            (((0.3079 * inputs.length) - (0.1723 * inputs.gusset) - (0.1508 * inputs.width) - 0.1593)) / 1000000;
    }

    if (inputs.bag_type === "Stitched with Gusset" && inputs.valve_or_open_mouth === "Valve" && inputs.length && (inputs.width+inputs.gusset)) {
        bag_volume = ((inputs.width + inputs.gusset) * (inputs.width + inputs.gusset)) *
            ((0.2355 * inputs.length) - (0.036 * inputs.gusset) - (0.088 * inputs.width)) / 1000000;
    }
    frappe.model.set_value(cdt, cdn, "manufacturing_bag_volume",bag_volume.toFixed(4));
    frm.refresh_field('manufacturing_bag_volume');
    // Calculate Consider Bag Weight
    const considered_bag_weight = Math.round(total_weight);

    // Update form fields with calculated values
    updateFormFields(frm, cdt, cdn, mb, top, bottom, valve, fabric_area, patch_area, bopp_area, bopp_weight, flat_fabric_width, second_ply_area, second_ply_weight, total_weight, considered_bag_weight);
}

/**
 * Calculate Main Body component values
 * @param {Object} inputs - Input parameters
 * @returns {Object} Main body calculations
 */
function calculateMainBody(inputs) {
    let cut_length;
    if (inputs.valve_or_open_mouth == "Open Mouth") {
        cut_length = inputs.length + (inputs.bottom_patch / 2) + inputs.bag_overlap;
    }
    else {
        cut_length = inputs.length + inputs.bottom_patch + inputs.bag_overlap;
    }
    const width = inputs.width;
    const lami_gsm = inputs.first_ply_gsm + inputs.lamination_gsm + inputs.mb_bopp_gsm;
    let wt = 0;
    if (inputs.bag_type == "Back Seam") {
        wt = inputs.fabric_area * lami_gsm;
    } else {
        wt = (cut_length * 2 * width / 1000000) * lami_gsm;
    }
    const mtr_wt = (wt / (cut_length / 1000));

    return {
        cut_length,
        width,
        lami_gsm,
        wt,
        mtr_wt
    };
}

/**
 * Calculate Top Patch component values
 * @param {Object} inputs - Input parameters
 * @returns {Object} Top patch calculations
 */
function calculateTopPatch(inputs) {
    let fabric_gsm = 0;
    let length = 0;
    let width = 0;
    let lami_gsm = 0;
    let patch_wt = 0;
    if (inputs.valve_or_open_mouth == "Valve") {
        fabric_gsm = inputs.first_ply_gsm
        if (inputs.valve_type == "Extended" || inputs.valve_type == "Pocket") {
            length = inputs.width - (inputs.top_patch / 2) - inputs.markup_for_length_patch_top;
        }
        else {
            length = inputs.width - inputs.top_patch - inputs.markup_for_length_patch_top;
        }

        width = inputs.top_patch - inputs.markup_for_top_patch_fabric_width;
        lami_gsm = fabric_gsm + 2 * inputs.lamination_gsm;

        patch_wt = (length * width / 1000000) * lami_gsm
    }

    return {
        fabric_gsm,
        length,
        width,
        lami_gsm,
        patch_wt,
        // mtr_wt
    };
}

/**
 * Calculate Bottom Patch component values
 * @param {Object} inputs - Input parameters
 * @returns {Object} Bottom patch calculations
 */
function calculateBottomPatch(inputs) {
    const fabric_gsm = inputs.first_ply_gsm;
    const length = inputs.width - inputs.bottom_patch - inputs.markup_for_bottom_patch_fabric_length;
    const width = inputs.bottom_patch - inputs.markup_for_bottom_patch_fabric_width;
    let lami_gsm;
    switch (inputs.number_of_ply) {
        case "1":
            lami_gsm = fabric_gsm + 2 * inputs.lamination_gsm;
            break;
        case "2":
            lami_gsm = fabric_gsm + 2 * inputs.lamination_gsm;
            break;
        case "3":
            lami_gsm = fabric_gsm + 2 * inputs.lamination_gsm;
            break;
        case "4":
            lami_gsm = fabric_gsm + 2 * inputs.lamination_gsm;
            break;
        default:
            break;
    }
    const patch_wt = (length * width / 1000000) * lami_gsm;

    return {
        fabric_gsm,
        length,
        width,
        lami_gsm,
        patch_wt,
        // mtr_wt
    };
}

/**
 * Calculate Valve component values
 * @param {Object} inputs - Input parameters
 * @returns {Object} Valve calculations
 */
function calculateValve(inputs) {
    let fabric_gsm = 0;
    let length_depth = 0;
    let width = 0;
    let lami_gsm = 0;
    let mb_wt = 0;

    if (inputs.valve_or_open_mouth == "Valve") {

        fabric_gsm = inputs.first_ply_gsm;

        if (inputs.valve_type == "Extended") {
            length_depth = inputs.valve_depth + inputs.extended_valve;
        }
        else if (inputs.valve_type == "Pocket") {
            length_depth = inputs.valve_depth + inputs.pocket;
        } else {
            length_depth = inputs.valve_depth;
        }

        width = inputs.top_patch * 2 + inputs.markup_for_length_of_valve;


        switch (inputs.number_of_ply) {
            case "1":
                lami_gsm = fabric_gsm + 2 * inputs.lamination_gsm;
                break;
            case "2":
                lami_gsm = fabric_gsm + 2 * inputs.lamination_gsm;
                break;
            case "3":
                lami_gsm = fabric_gsm + 2 * inputs.lamination_gsm;
                break;
            case "4":
                lami_gsm = fabric_gsm + 2 * inputs.lamination_gsm;
                break;
            default:
                break;
        }

        mb_wt = inputs.valve_area * lami_gsm;
    }

    return {
        fabric_gsm,
        length_depth,
        width,
        lami_gsm,
        mb_wt,
        // mtr_wt
    };
}

/**
 * Update form fields with calculated values
 * @param {Object} frm - Form object
 * @param {string} cdt - Child doctype
 * @param {string} cdn - Child docname
 * @param {Object} mb - Main body values
 * @param {Object} top - Top patch values
 * @param {Object} bottom - Bottom patch values
 * @param {Object} valve - Valve values
 * @param {number} total_weight - Total bag weight
 * @param {number} considered_bag_weight - Considered Bag Weight
 */
function updateFormFields(frm, cdt, cdn, mb, top, bottom, valve, fabric_area, patch_area, bopp_area, bopp_weight, flat_fabric_width, second_ply_area, second_ply_weight, total_weight, considered_bag_weight) {
    // Set Main Body field values
    frappe.model.set_value(cdt, cdn, 'mb_cut_length', mb.cut_length || 0);
    frappe.model.set_value(cdt, cdn, 'mb_width', mb.width || 0);
    frappe.model.set_value(cdt, cdn, 'mb_lami_gsm', mb.lami_gsm || 0);
    frappe.model.set_value(cdt, cdn, 'mb_wt', mb.wt.toFixed(2) || 0);
    frappe.model.set_value(cdt, cdn, 'mb_mtr_wt', mb.mtr_wt.toFixed(2) || 0);

    // Set Top Patch field values
    frappe.model.set_value(cdt, cdn, 'top_fabric_gsm', top.fabric_gsm || 0);
    frappe.model.set_value(cdt, cdn, 'top_length', top.length || 0);
    frappe.model.set_value(cdt, cdn, 'top_width', top.width || 0);
    frappe.model.set_value(cdt, cdn, 'top_lami_gsm', top.lami_gsm || 0);
    frappe.model.set_value(cdt, cdn, 'top_patch_wt', top.patch_wt.toFixed(2) || 0);

    // Set Bottom Patch field values
    frappe.model.set_value(cdt, cdn, 'bottom_fabric_gsm', bottom.fabric_gsm || 0);
    frappe.model.set_value(cdt, cdn, 'bottom_length', bottom.length || 0);
    frappe.model.set_value(cdt, cdn, 'bottom_width', bottom.width || 0);
    frappe.model.set_value(cdt, cdn, 'bottom_lami_gsm', bottom.lami_gsm || 0);
    frappe.model.set_value(cdt, cdn, 'bottom_patch_wt', bottom.patch_wt.toFixed(2) || 0);

    // Set Valve field values
    frappe.model.set_value(cdt, cdn, 'valve_fabric_gsm', valve.fabric_gsm || 0);
    frappe.model.set_value(cdt, cdn, 'valve_length_depth', valve.length_depth || 0);
    frappe.model.set_value(cdt, cdn, 'valve_width', valve.width || 0);
    frappe.model.set_value(cdt, cdn, 'valve_lami_gsm', valve.lami_gsm || 0);
    frappe.model.set_value(cdt, cdn, 'valve_mb_wt', valve.mb_wt.toFixed(2) || 0);

    frappe.model.set_value(cdt, cdn, 'fabric_area', fabric_area.toFixed(4) || 0);
    frappe.model.set_value(cdt, cdn, 'patch_area', patch_area.toFixed(4) || 0);
    frappe.model.set_value(cdt, cdn, 'bopp_area', bopp_area.toFixed(4) || 0);
    frappe.model.set_value(cdt, cdn, 'bopp_weight', bopp_weight.toFixed(2) || 0);


    frappe.model.set_value(cdt, cdn, 'flat_fabric_width', flat_fabric_width.toFixed(2) || 0);
    frappe.model.set_value(cdt, cdn, 'second_ply_area', second_ply_area.toFixed(4) || 0);
    frappe.model.set_value(cdt, cdn, 'second_ply_weight', second_ply_weight.toFixed(2) || 0);


    // Set Total Weight
    frappe.model.set_value(cdt, cdn, 'total_weight', total_weight.toFixed(2) || 0);

    // Set Consider Weight
    frappe.model.set_value(cdt, cdn, 'considered_bag_weight', considered_bag_weight.toFixed(2) || 0);

    // Refresh the table field
    frm.refresh_field('custom_manufacturing_');
}

// Override duplicate button to generate new ID instantly
$(document).on('click', '[data-fieldname="custom_manufacturing_"] .grid-duplicate-row', function() {
    setTimeout(function() {
        let frm = cur_frm;
        if (!frm || frm.doctype !== 'Opportunity') return;
        
        let rows = frm.doc.custom_manufacturing_ || [];
        
        // Find the last added row (the duplicated one)
        if (rows.length > 0) {
            let last_row = rows[rows.length - 1];
            generate_manufacturing_sample_id_instantly(frm, 'Manufacturing Sample', last_row.name);
        }
    }, 100);
});

function generate_manufacturing_sample_id_instantly(frm, cdt, cdn) {
    let row = locals[cdt][cdn];
    
    console.log("Generating Manufacturing Sample ID...");
    
    let existing_rows = frm.doc.custom_manufacturing_ || [];
    let existing_ids = existing_rows
        .filter(r => r.manufacturing_sample_id && r.manufacturing_sample_id.startsWith('MANU-'))
        .map(r => r.manufacturing_sample_id);
    
    let max_num = 0;
    existing_ids.forEach(id => {
        let num = parseInt(id.replace('MANU-', ''));
        if (!isNaN(num) && num > max_num) {
            max_num = num;
        }
    });
    
    let new_num = max_num + 1;
    let new_id = `MANU-${String(new_num).padStart(5, '0')}`;
    
    while (existing_ids.includes(new_id)) {
        new_num++;
        new_id = `MANU-${String(new_num).padStart(5, '0')}`;
    }
    
    frappe.model.set_value(cdt, cdn, 'manufacturing_sample_id', new_id);
    console.log(`Generated Manufacturing Sample ID: ${new_id}`);
}

frappe.ui.form.on('Manufacturing Sample', {
    custom_manufacturing__add: function(frm, cdt, cdn) {
        generate_manufacturing_sample_id_instantly(frm, cdt, cdn);
    }
});