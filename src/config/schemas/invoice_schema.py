"""Invoice and receipt schema definitions."""

from datetime import date
from typing import Literal

from pydantic import BaseModel, Field


class LineItem(BaseModel):
    """Schema for invoice line item."""

    description: str = Field(..., description="Item description")
    quantity: float = Field(..., ge=0, description="Quantity")
    unit_price: float = Field(..., description="Unit price")
    amount: float = Field(..., description="Total amount for line item")
    tax_amount: float | None = Field(default=None, ge=0, description="Tax amount")
    discount_amount: float | None = Field(default=None, ge=0, description="Discount amount")


class InvoiceSchema(BaseModel):
    """Schema for invoice documents."""

    invoice_number: str = Field(..., description="Invoice number")
    invoice_date: date = Field(..., description="Invoice date")
    due_date: date | None = Field(default=None, description="Payment due date")

    # Vendor information
    vendor_name: str = Field(..., description="Vendor/seller name")
    vendor_address: str | None = Field(default=None, description="Vendor address")
    vendor_tax_id: str | None = Field(default=None, description="Vendor tax ID")
    vendor_contact: str | None = Field(default=None, description="Vendor contact info")

    # Customer information
    customer_name: str = Field(..., description="Customer/buyer name")
    customer_address: str | None = Field(default=None, description="Customer address")
    customer_tax_id: str | None = Field(default=None, description="Customer tax ID")

    # Financial details
    line_items: list[LineItem] = Field(default_factory=list, description="Invoice line items")
    subtotal: float = Field(..., description="Subtotal before tax")
    tax_amount: float = Field(default=0.0, ge=0, description="Total tax amount")
    total_amount: float = Field(..., description="Total amount due")
    currency: str = Field(default="USD", description="Currency code")

    # Additional information
    payment_terms: str | None = Field(default=None, description="Payment terms")
    purchase_order: str | None = Field(default=None, description="Purchase order number")
    notes: str | None = Field(default=None, description="Additional notes")


class ReceiptSchema(BaseModel):
    """Schema for receipt documents."""

    receipt_number: str | None = Field(default=None, description="Receipt number")
    transaction_date: date = Field(..., description="Transaction date")
    transaction_time: str | None = Field(default=None, description="Transaction time")

    # Merchant information
    merchant_name: str = Field(..., description="Merchant name")
    merchant_address: str | None = Field(default=None, description="Merchant address")
    merchant_phone: str | None = Field(default=None, description="Merchant phone")

    # Transaction details
    line_items: list[LineItem] = Field(default_factory=list, description="Receipt line items")
    subtotal: float = Field(..., description="Subtotal")
    tax_amount: float = Field(default=0.0, ge=0, description="Tax amount")
    tip_amount: float | None = Field(default=None, ge=0, description="Tip amount")
    total_amount: float = Field(..., description="Total amount paid")
    currency: str = Field(default="USD", description="Currency code")

    # Payment information
    payment_method: Literal["cash", "credit", "debit", "check", "other"] | None = Field(
        default=None, description="Payment method"
    )
    card_last_four: str | None = Field(default=None, description="Last 4 digits of card")


class ExpenseReportSchema(BaseModel):
    """Schema for expense report aggregating multiple receipts."""

    report_id: str = Field(..., description="Expense report ID")
    employee_name: str = Field(..., description="Employee name")
    employee_id: str | None = Field(default=None, description="Employee ID")
    submission_date: date = Field(..., description="Submission date")
    period_start: date = Field(..., description="Expense period start")
    period_end: date = Field(..., description="Expense period end")

    receipts: list[ReceiptSchema] = Field(default_factory=list, description="Receipts included in report")
    total_amount: float = Field(..., description="Total expense amount")
    currency: str = Field(default="USD", description="Currency code")

    status: Literal["draft", "submitted", "approved", "rejected"] = Field(default="draft", description="Report status")
    approver_notes: str | None = Field(default=None, description="Approver notes")
