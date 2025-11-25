// Copyright (c) 2025, Mohan and contributors
// For license information, please see license.txt

// frappe.ui.form.on("Attendance Sheet", {
// 	refresh(frm) {

// 	},
// });

frappe.ui.form.on('Member Ship Plan', {
    
    start_date: function(frm) {
        calculate_expiry(frm);
    },
    
    duration: function(frm) {
        calculate_expiry(frm);
    }
});

function calculate_expiry(frm) {
    if (frm.doc.start_date && frm.doc.duration) {
        let months = 0;
        let plan_name = frm.doc.duration;


        
        if (plan_name.includes("Monthly")) {
            months = 1;
        } 
        else if (plan_name.includes("Quarterly") || plan_name.includes("3 Months")) {
            months = 3;
        } 
        else if (plan_name.includes("Half-Year") || plan_name.includes("6 Months")) {
            months = 6;
        } 
        else if (plan_name.includes("Annual") || plan_name.includes("1 Year")) {
            months = 12;
        }

       
        if (months > 0) {
            
            let new_date = frappe.datetime.add_months(frm.doc.start_date, months);

            
            new_date = frappe.datetime.add_days(new_date, -1);

            
            frm.set_value('expire_date', new_date);
        }
    }
}