frappe.listview_settings['Lead'] = {
    onload: function (listview) {
        setTimeout(() => {
            if (listview.filter_area) {
                listview.filter_area.clear();
            }
        }, 100);
    }
};
