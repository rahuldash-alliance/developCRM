let prev_rm_type = null;
let prev_currency = null;
let manual_conversion_override = {};

function clear_taxes(frm) {
    // Clear template link
    if (frm.doc.taxes_and_charges) {
        frm.set_value("taxes_and_charges", null);
    }

    // Clear child table
    if (frm.doc.taxes && frm.doc.taxes.length) {
        frm.clear_table("taxes");
        frm.refresh_field("taxes");
    }
}
frappe.ui.form.on("Quotation", {

    item_code(frm, cdt, cdn) {
        const row = locals[cdt][cdn];

        if (row.item_code) {
            frappe.model.set_value(cdt, cdn, 'rate', 0);
            frappe.model.set_value(cdt, cdn, 'amount', 0);
            frappe.model.set_value(cdt, cdn, 'custom_custom_base_rate', 0);
        }
    },
    onload(frm) {
        if (frm.doc.__islocal) {
            clear_taxes(frm);

            setTimeout(() => {
                if (frm.doc.__islocal) {
                    clear_taxes(frm);
                }
            }, 300);
        }
        prev_rm_type = frm.doc.custom_rm_type;
        prev_currency = frm.doc.currency;
    },

    refresh(frm) {

        // Limit "Quotation To" options
        frm.set_query("quotation_to", () => ({
            filters: {
                name: ["in", ["Customer", "Lead", "Prospect", "Opportunity"]],
            },
        }));
        if (frm.doc.__islocal) {
            clear_taxes(frm);
        }
        // Request For Sample
        if (frm.doc.docstatus === 0) {
            frm.add_custom_button(
                __("Request For Sample"),
                () => frm.events.send_sample_request(frm),
                __("Create")
            );
        }

        // Manual "force refresh" for saved quotations
        if (!frm.doc.__islocal) {
            // frm.add_custom_button(
            //     __("Refresh USD→INR (force)"),
            //     () => {
            //         frappe.call({
            //             method: "tcb_crm.doc_events.quotation.refresh_quotation_exchange_rate",
            //             args: { name: frm.doc.name },
            //             freeze: true,
            //             freeze_message: __("Refreshing USD→INR rate..."),
            //             callback(r) {
            //                 if (r.message && r.message.success) {
            //                     frm.reload_doc();
            //                     frappe.show_alert({
            //                         message: __(
            //                             "USD→INR refreshed: {0} — {1}",
            //                             [r.message.new_rate, r.message.provider]
            //                         ),
            //                         indicator: "green",
            //                     });
            //                 } else {
            //                     frappe.msgprint(
            //                         __(
            //                             "Unable to refresh the USD→INR rate. {0}",
            //                             [r.message ? r.message.message || "" : ""]
            //                         )
            //                     );
            //                 }
            //             },
            //         });
            //     },
            //     __("Actions")
            // );

            frm.add_custom_button(
                __("Quot as per specification"),
                () => {
                    frappe.set_route("query-report", "Quotation Specification History", {
                        quotation: frm.doc.name
                    });
                },
                __("Actions")
            );

            frm.add_custom_button(
                __("Quot for the Customer"),
                () => {
                    if (frm.doc.contact_person) {
                        // frappe.msgprint("Debug: Opening report for " + frm.doc.contact_person);
                        frappe.set_route("query-report", "Customer Quotation History", {
                            contact: frm.doc.contact_person
                        });
                    } else {
                        frappe.msgprint(__("Please select a Contact Person first."));
                    }
                },
                __("Actions")
            );
        }

        // Attach child triggers only once
        if (!frm._conversion_triggers_attached) {
            frm._conversion_triggers_attached = true;
            frappe.ui.form.on("Quotation Item", {
                rate: function (frm, cdt, cdn) {
                    if (!frappe.flags.updating_rates) {
                        frm.events.calculate_rates(frm);
                    }
                },
                custom_conversion_value: function (frm, cdt, cdn) {
                    if (!frappe.flags.updating_rates && !frappe.flags.programmatic_change) {
                        frm.events.calculate_rates(frm);
                    }
                },
            });
        }
    },
    taxes_and_charges(frm) {
        // Prevent any tax template from being set on new quotations
        if (frm.doc.__islocal && frm.doc.taxes_and_charges) {
            frm.set_value("taxes_and_charges", null);
            clear_taxes(frm);
        }
    },
    shipping_address_name(frm) {

        if (frm.doc.quotation_to === "Opportunity") {
            frm.events.auto_set_currency(frm);
            frm.events.calculate_rates(frm);
            return;
        }
        frm.events.auto_set_currency(frm);

        const preserveRate =
            (!frm.doc.__islocal && frm.doc.custom_exchange_price_for_rm_value) ||
                frm._rm_manual_override
                ? true
                : false;

        frappe.call({
            method: "tcb_crm.doc_events.quotation.get_rm_for_type",
            args: {
                rm_type: frm.doc.custom_rm_type,
                shipping_address_name: frm.doc.shipping_address_name,
                force_refresh: false,
                preserve_existing_rate: preserveRate,
                current_exchange_price: frm.doc.custom_exchange_price_for_rm_value,
                async_refresh: true,
                target_currency: frm.doc.custom_conversion_currency || null,
            },
            callback(r) {
                if (r.message && r.message.custom_exchange_price_for_rm_value !== undefined) {
                    frm._rm_manual_override = false;
                    frm.set_value(
                        "custom_exchange_price_for_rm_value",
                        r.message.custom_exchange_price_for_rm_value
                    );
                }
            },
        });

        frm.events.calculate_rates(frm);
    },

    custom_rm_type(frm) {
        const preserveRate =
            (!frm.doc.__islocal && frm.doc.custom_exchange_price_for_rm_value) ||
                frm._rm_manual_override
                ? true
                : false;

        frappe.call({
            method: "tcb_crm.doc_events.quotation.get_rm_for_type",
            args: {
                rm_type: frm.doc.custom_rm_type,
                shipping_address_name: frm.doc.shipping_address_name,
                force_refresh: false,
                preserve_existing_rate: preserveRate,
                current_exchange_price: frm.doc.custom_exchange_price_for_rm_value,
                async_refresh: true,
                target_currency: frm.doc.custom_conversion_currency || null,
            },
            freeze: true,
            freeze_message: __("Fetching RM & exchange rates..."),
            callback(r) {
                if (!r.message) return;

                if (r.message.custom_rm_value !== undefined) {
                    frm.set_value("custom_rm_value", r.message.custom_rm_value);
                }
                if (r.message.custom_exchange_price_for_rm_value !== undefined) {
                    frm.set_value(
                        "custom_exchange_price_for_rm_value",
                        r.message.custom_exchange_price_for_rm_value
                    );
                }

                if (preserveRate) {
                    frappe.show_alert({
                        message: __(
                            "Exchange rate preserved at {0}",
                            [frm.doc.custom_exchange_price_for_rm_value]
                        ),
                        indicator: "blue",
                    });
                } else if (r.message.custom_exchange_rate_provider) {
                    if (r.message.rm_conversion) {
                        const c = r.message.rm_conversion;
                        frappe.show_alert({
                            message: __(
                                "RM conversion: {0}→{1}: {2} ({3})",
                                [c.source, c.target, c.rate, c.provider || "unknown"]
                            ),
                            indicator: "green",
                        });
                    } else {
                        const src = r.message.custom_exchange_rate_provider;
                        frappe.show_alert({
                            message: __(
                                "USD→INR: {0} — {1}",
                                [r.message.custom_exchange_price_for_rm_value, src]
                            ),
                            indicator: "green",
                        });
                    }
                }

                frm.events.calculate_rates(frm);

                // For non-India shipping with Domestic/Deemed RM, force a live refresh sync
                try {
                    if (
                        frm.doc.shipping_address_name &&
                        frm.doc.custom_rm_type &&
                        ["Domestic", "Deemed"].includes(frm.doc.custom_rm_type)
                    ) {
                        frappe.db.get_value(
                            "Address",
                            frm.doc.shipping_address_name,
                            "country",
                            (val) => {
                                const country = (val && val.country) || "";
                                if (country && country.toLowerCase() !== "india") {
                                    frappe.call({
                                        method: "tcb_crm.doc_events.quotation.get_rm_for_type",
                                        args: {
                                            rm_type: frm.doc.custom_rm_type,
                                            shipping_address_name: frm.doc.shipping_address_name,
                                            force_refresh: true,
                                            preserve_existing_rate: false,
                                            current_exchange_price: null,
                                            async_refresh: false,
                                            target_currency: frm.doc.custom_conversion_currency || null,
                                        },
                                        freeze: true,
                                        freeze_message: __("Refreshing live RM exchange rate..."),
                                        callback(rr) {
                                            if (
                                                rr.message &&
                                                rr.message.custom_exchange_price_for_rm_value !== undefined
                                            ) {
                                                frm.set_value(
                                                    "custom_exchange_price_for_rm_value",
                                                    rr.message.custom_exchange_price_for_rm_value
                                                );
                                                if (rr.message.custom_exchange_rate_provider) {
                                                    frappe.show_alert({
                                                        message: __(
                                                            "USD→INR: {0} — {1}",
                                                            [
                                                                rr.message
                                                                    .custom_exchange_price_for_rm_value,
                                                                rr.message
                                                                    .custom_exchange_rate_provider,
                                                            ]
                                                        ),
                                                        indicator: "green",
                                                    });
                                                }
                                                frm.events.calculate_rates(frm);
                                            }
                                        },
                                    });
                                }
                            }
                        );
                    }
                } catch (e) {
                    // Non-fatal: rely on cached rate
                }
            },
        });

        // Update prev_rm_type after server call
        prev_rm_type = frm.doc.custom_rm_type;
    },

    custom_rm_value(frm) {
        frm.events.calculate_rates(frm);
    },

    custom_exchange_price_for_rm_value(frm) {
        // Mark manual override and recalc using this manual display rate
        frm._rm_manual_override = true;
        frm.events.calculate_rates(frm);
    },

    currency(frm) {
        frm.events.calculate_rates(frm);
        prev_currency = frm.doc.currency;
    },

    custom_conversion_currency(frm) {
        frm.events.calculate_rates(frm);
    },

    auto_set_currency(frm) {
        if (!frm.doc.shipping_address_name) return;

        frappe.db.get_value(
            "Address",
            frm.doc.shipping_address_name,
            "country",
            (r) => {
                if (r && r.country === "India" && frm.doc.currency !== "INR") {
                    frm.set_value("currency", "INR");
                    frappe.show_alert({
                        message: __("Currency auto-changed to INR for India shipping"),
                        indicator: "blue",
                    });
                }
            }
        );
    },

    calculate_rates(frm) {
        if (frappe.flags.updating_rates) return;

        frappe.call({
            method: "tcb_crm.doc_events.quotation.calculate_quotation_rates",
            args: {
                doc: JSON.stringify(frm.doc),
                prev_rm_type: prev_rm_type,
                prev_currency: prev_currency,
            },
            freeze: false,
            callback(r) {
                if (r.message && r.message.success && r.message.data) {
                    frm.events.update_item_rates(frm, r.message.data);
                }
            },
        });
    },
    incoterm(frm) {
        if (!frappe.flags.updatingrates) {
            frm.events.calculate_rates(frm);
        }
    },

    custom_port_of_loading(frm) {
        if (!frappe.flags.updatingrates) {
            frm.events.calculate_rates(frm);
        }
    },

    custom_delivery_port(frm) {
        if (!frappe.flags.updatingrates) {
            frm.events.calculate_rates(frm);
        }
    },

    custom_container_size(frm) {
        if (!frappe.flags.updatingrates) {
            frm.events.calculate_rates(frm);
        }
    },
    update_item_rates(frm, data) {
        const {
            items,
            custom_rm_value,
            currency,
            custom_exchange_price_for_rm_value,
            custom_exchange_rate_provider,
        } = data;

        if (custom_rm_value !== undefined && custom_rm_value !== null) {
            frm.set_value("custom_rm_value", custom_rm_value);
        }
        if (currency && frm.doc.currency !== currency) {
            frm.set_value("currency", currency);
        }
        if (custom_exchange_price_for_rm_value) {
            // Respect manual override only if user specifically edited field
            if (!frm._rm_manual_override) {
                frm.set_value(
                    "custom_exchange_price_for_rm_value",
                    custom_exchange_price_for_rm_value
                );
            }
        }

        // Optional alerts for provider / conversions
        if (custom_exchange_rate_provider && custom_exchange_price_for_rm_value) {
            // keep silent, but can be enabled for debugging
        }

        if (data.conversion_applied && data.conversion_applied.length > 0) {
            // same here: can be used for debugging
        }

        if (items && items.length > 0) {
            frappe.flags.updating_rates = true;

            (frm.doc.items || []).forEach((row) => {
                const updated_item = items.find((i) => i.name === row.name);
                if (!updated_item) return;

                const formatted_custom_rate =
                    updated_item.custom_quotation_rate !== undefined &&
                        updated_item.custom_quotation_rate !== null
                        ? parseFloat(updated_item.custom_quotation_rate).toFixed(6) +
                        (data.custom_conversion_currency_currency
                            ? " " + data.custom_conversion_currency_currency
                            : "")
                        : undefined;

                const fields_to_update = {
                    custom_custom_base_rate: updated_item.custom_custom_base_rate,
                    custom_conversion_value: updated_item.custom_conversion_value,
                    rate: updated_item.rate,
                    amount: updated_item.amount,
                    description: updated_item.description,
                    custom_quotation_rate: formatted_custom_rate,
                };

                Object.entries(fields_to_update).forEach(([field, value]) => {
                    if (value !== undefined) {
                        frappe.model.set_value(row.doctype, row.name, field, value);
                    }
                });
            });

            frm.refresh_field("items");

            setTimeout(() => {
                frappe.flags.updating_rates = false;
            }, 200);
        }
    },

    send_sample_request(frm) {
        const recipient = frm.doc.contact_email || frm.doc.customer_email;

        if (!recipient) {
            frappe.msgprint(__("Please set Contact Email or Customer Email first"));
            return;
        }

        const email_subject = `Request for Sample - ${frm.doc.name}`;
        const email_content = `
            <p>Dear ${frm.doc.party_name || "Customer"},</p>
            <p>We would like to request a sample for the following opportunity:</p>
            <table style="width:100%;border-collapse:collapse;margin:20px 0;">
                <tr>
                    <td style="padding:8px;border:1px solid #ddd;background-color:#f9f9f9;font-weight:bold;">
                        Opportunity
                    </td>
                    <td style="padding:8px;border:1px solid #ddd;">
                        ${frm.doc.name}
                    </td>
                </tr>
                <tr>
                    <td style="padding:8px;border:1px solid #ddd;background-color:#f9f9f9;font-weight:bold;">
                        Customer
                    </td>
                    <td style="padding:8px;border:1px solid #ddd;">
                        ${frm.doc.party_name || "N/A"}
                    </td>
                </tr>
            </table>
            <p>Please provide the sample at your earliest convenience.</p>
            <p>Best regards,<br/>${frappe.session.user_fullname}<br/>${frappe.boot.user.email}</p>
        `;

        new frappe.views.CommunicationComposer({
            doc: frm.doc,
            frm: frm,
            subject: email_subject,
            recipients: recipient,
            attach_document_print: false,
            message: email_content,
            real_name: frappe.session.user_fullname,
        });
    },
});

frappe.ui.form.on("Quotation Item", {
    custom_manufacturing_at(frm, cdt, cdn) {
        const row = locals[cdt][cdn];
        manual_conversion_override[cdn] = false;

        if (!row.custom_manufacturing_at || !row.item_code) {
            return;
        }

        frappe.call({
            method: "tcb_crm.doc_events.quotation.get_conversion_for_manufacturing",
            args: {
                manufacturing_at: row.custom_manufacturing_at,
                doc: JSON.stringify(frm.doc),
                item_code: row.item_code,
            },
            freeze: false,
            callback(r) {
                if (r.message && r.message.conversion_value) {
                    frappe.flags.programmatic_change = true;
                    frappe.model.set_value(
                        cdt,
                        cdn,
                        "custom_conversion_value",
                        r.message.conversion_value
                    );

                    setTimeout(() => {
                        frappe.flags.programmatic_change = false;
                        frm.events.calculate_rates(frm);
                    }, 100);
                }
            },
        });
    },

    custom_conversion_value(frm, cdt, cdn) {
        if (frappe.flags.programmatic_change || frappe.flags.updating_rates) return;

        const row = locals[cdt][cdn];
        if (row.custom_conversion_value) {
            manual_conversion_override[cdn] = true;
            frm.events.calculate_rates(frm);
        }
    },
    custom_bags_per_pallet_bale(frm, cdt, cdn) {
        if (!frappe.flags.updatingrates) {
            frm.events.calculate_rates(frm);
        }
    },

    custom_bale_pallet_per_container_truck(frm, cdt, cdn) {
        if (!frappe.flags.updatingrates) {
            frm.events.calculate_rates(frm);
        }
    },
    form_render(frm, cdt, cdn) {
        if (manual_conversion_override[cdn] === undefined) {
            manual_conversion_override[cdn] = false;
        }
    },
});
