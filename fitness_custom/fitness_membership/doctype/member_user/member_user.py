# Copyright (c) 2025, Mohan and contributors
# For license information, please see license.txt

# import frappe
# add near top of file
import frappe
from frappe import _
from frappe.utils import add_months, getdate, today
from typing import Optional, Dict, Any

@frappe.whitelist()
def get_plan_dates(plan_name: str, start_date: Optional[str] = None) -> Dict[str, Any]:
    if not plan_name:
        return {}

    try:
        plan = frappe.get_doc("Member Ship Plan", plan_name)
    except Exception:
        return {}

    
    duration = None
    for f in ("tenure_months", "duration_months", "tenure", "duration"):
        if hasattr(plan, f) and getattr(plan, f) not in (None, ""):
            try:
                duration = int(getattr(plan, f))
                break
            except Exception:
                duration = None

   
    plan_price = None
    for f in ("price", "plan_price", "amount", "cost", "fee"):
        if hasattr(plan, f) and getattr(plan, f) not in (None, ""):
            try:
                plan_price = float(getattr(plan, f))
                break
            except Exception:
                plan_price = None

    
    membership_status = None
    for f in ("default_status", "membership_status", "status"):
        if hasattr(plan, f) and getattr(plan, f) not in (None, ""):
            membership_status = getattr(plan, f)
            break
    if not membership_status:
        membership_status = "Active"

    
    sd = None
    if start_date:
        try:
            sd = getdate(start_date)
        except Exception:
            sd = None

    if not sd and hasattr(plan, "start_date") and getattr(plan, "start_date", None):
        try:
            sd = getdate(getattr(plan, "start_date"))
        except Exception:
            sd = None

    if not sd:
        sd = getdate(today())

    ed = None
    if duration and duration > 0:
        ed = add_months(sd, duration)
       
        ed = frappe.utils.add_days(ed, -1)
    else:
        if hasattr(plan, "end_date") and getattr(plan, "end_date", None):
            ed = getdate(getattr(plan, "end_date"))
        else:
            ed = None

    return {
        "plan_name": plan.name,
        "duration_months": duration,
        "plan_price": plan_price,
        "membership_status": membership_status,
        "start_date": str(sd) if sd else None,
        "end_date": str(ed) if ed else None,
    }
