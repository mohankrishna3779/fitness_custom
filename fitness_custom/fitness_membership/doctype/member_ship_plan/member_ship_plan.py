# Copyright (c) 2025, Mohan and contributors
# For license information, please see license.txt

# import frappe
# Path: apps/fitness_custom/fitness_custom/doctype/member_ship_plan/member_ship_plan.py

# Server Script: Auto Deactivate Expired Memberships
# Script Type: Scheduled (run daily)

# Filepath: apps/fitness_custom/fitness_custom/doctype/member_ship_plan/__init__.py
# This file is required for Python to treat this directory as a package.
# Copyright (c) 2025, fitness_custom and contributors
# For license information, please see license.txt

from __future__ import annotations
import frappe
from frappe.model.document import Document
from frappe import _
from frappe.utils import add_months, today, getdate
from datetime import date
from typing import Optional, Any


_TITLE_CANDIDATES = ("plan_name", "plan_title", "title", "name", "label")
_PRICE_CANDIDATES = ("price", "plan_price", "amount", "cost", "fee")
_TENURE_CANDIDATES = ("tenure_months", "tenure", "duration", "duration_months")

class MemberShipPlan(Document):
    """
    Controller for 'Member Ship Plan'.
    Handles auto-naming, robust field detection, and membership creation/renewal.
    """

    def autoname(self) -> None:
        """
        Auto-sets the name of the document.
        Priority: Plan Code > Plan Title > Generated Hash
        """
        if getattr(self, "plan_code", None):
            self.name = self.plan_code
            return

        title = self._get_plan_title()
        if title:
            self.name = frappe.scrub(str(title))[:140]
            return

        self.name = f"PLAN-{frappe.generate_hash(length=6)}"

    def validate(self) -> None:
        """Runs validation before saving."""
        if not self._get_plan_title():
            frappe.throw(_("Please set a Plan Title (e.g., 'plan_name' or 'title')"))

       
        self._load_price_and_tenure()
        self._compute_derived_fields()

    def after_insert(self) -> None:
        frappe.logger().info(f"Membership Plan created: {self.name}")

    def on_trash(self) -> None:
        """Prevent deletion if linked to existing Members."""
        if frappe.db.exists("Member", {"membership_plan": self.name}):
            frappe.throw(_("Cannot delete this Plan because it is linked to existing Members."))

  
    def _get_plan_title(self) -> Optional[str]:
        return str(self._get_first_field_value(_TITLE_CANDIDATES) or "")

    def _get_first_field_value(self, candidates: tuple) -> Any:
        for f in candidates:
            if hasattr(self, f) and getattr(self, f) not in (None, ""):
                return getattr(self, f)
        return None

    def _load_price_and_tenure(self) -> None:
        """Safely loads price and tenure into internal variables."""
        try:
            self._price = float(self._get_first_field_value(_PRICE_CANDIDATES) or 0.0)
        except (ValueError, TypeError):
            self._price = 0.0

        try:
            self._tenure = int(self._get_first_field_value(_TENURE_CANDIDATES) or 0)
        except (ValueError, TypeError):
            self._tenure = 0

    def _compute_derived_fields(self) -> None:
        """Calculates 'Price Per Month' for reporting."""
        if self._tenure > 0:
            self.price_per_month = round(self._price / self._tenure, 2)
        else:
            self.price_per_month = 0.0

   
    @frappe.whitelist()
    def renew_membership(self, member_name: str, additional_months: int = None) -> dict:
        """
        Extends the End Date of a Member.
        If Member is expired, restarts from Today.
        If Member is active, adds months to current End Date.
        """
        if not member_name:
            frappe.throw(_("Member Name is required."))

        member_doc = frappe.get_doc("Member", member_name)

     
        months_to_add = int(additional_months) if additional_months else self._tenure
        if months_to_add <= 0:
            frappe.throw(_("Renewal duration must be greater than 0 months."))

        current_date = getdate(today())
        current_end = getdate(member_doc.end_date) if member_doc.end_date else None

        if current_end and current_end >= current_date:
            base_date = current_end
        else:
            base_date = current_date

    
        new_end_date = add_months(base_date, months_to_add)

       
        member_doc.end_date = new_end_date
        if not member_doc.start_date:
            member_doc.start_date = base_date
        
        member_doc.status = "Active"
        member_doc.save(ignore_permissions=True)
        
        frappe.msgprint(_("Membership renewed until {0}").format(new_end_date))

        return {"status": "success", "new_end_date": new_end_date}



def mark_expired_memberships():
    """
    Scheduled task to mark members as 'Expired' if their End Date has passed.
    """
    current_date = today()
    
    
    frappe.db.sql("""
        UPDATE `tabMember`
        SET status = 'Expired'
        WHERE end_date < %s 
        AND status = 'Active'
    """, (current_date,))
    
    frappe.db.commit()