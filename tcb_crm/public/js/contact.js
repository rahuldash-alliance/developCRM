frappe.ui.form.on("Contact", {
      onload: function(frm) {
          if (frm.is_new()) {
              var custom_customer_type_ = localStorage.getItem("custom_customer_type_");
              if (custom_customer_type_) {
                  frm.set_value("custom_customer_type_", custom_customer_type_);
                  localStorage.removeItem("custom_customer_type_");
              }
          }
      }
  });
