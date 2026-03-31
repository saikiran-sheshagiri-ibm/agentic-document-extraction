"""Tax document schema definitions."""

from datetime import date
from typing import Literal

from pydantic import BaseModel, Field


class Form1099Schema(BaseModel):
    """Schema for 1099 tax forms (various types)."""

    form_type: Literal["1099-MISC", "1099-NEC", "1099-INT", "1099-DIV", "1099-B"] = Field(
        ..., description="Type of 1099 form"
    )
    tax_year: int = Field(..., description="Tax year")
    payer_name: str = Field(..., description="Payer name")
    payer_tin: str = Field(..., description="Payer TIN/EIN")
    recipient_name: str = Field(..., description="Recipient name")
    recipient_tin: str = Field(..., description="Recipient TIN/SSN")
    total_amount: float = Field(..., description="Total amount reported")
    federal_tax_withheld: float | None = Field(default=None, description="Federal income tax withheld")
    state_tax_withheld: float | None = Field(default=None, description="State tax withheld")


class FormW9Schema(BaseModel):
    """Schema for W-9 form (Request for Taxpayer Identification)."""

    name: str = Field(..., description="Name as shown on income tax return")
    business_name: str | None = Field(default=None, description="Business name/DBA if different")
    federal_tax_classification: Literal[
        "individual", "c_corporation", "s_corporation", "partnership", "trust_estate", "llc", "other"
    ] = Field(..., description="Federal tax classification")
    address: str = Field(..., description="Address")
    city_state_zip: str = Field(..., description="City, state, and ZIP")
    account_numbers: str | None = Field(default=None, description="Account number(s)")
    taxpayer_identification_number: str = Field(..., description="SSN or EIN")
    signature_date: date | None = Field(default=None, description="Date signed")


class Form1040Schedule(BaseModel):
    """Schema for 1040 Schedule (e.g., Schedule C for business income)."""

    schedule_type: Literal["A", "B", "C", "D", "E", "F"] = Field(..., description="Schedule type")
    tax_year: int = Field(..., description="Tax year")
    taxpayer_name: str = Field(..., description="Taxpayer name")
    taxpayer_ssn: str = Field(..., description="Taxpayer SSN")

    # Schedule C specific (business income)
    business_name: str | None = Field(default=None, description="Business name")
    principal_business_code: str | None = Field(default=None, description="Principal business code")
    gross_receipts: float | None = Field(default=None, description="Gross receipts or sales")
    total_expenses: float | None = Field(default=None, description="Total expenses")
    net_profit_loss: float | None = Field(default=None, description="Net profit or loss")

    # Generic income/deduction fields
    total_income: float | None = Field(default=None, description="Total income from schedule")
    total_deductions: float | None = Field(default=None, description="Total deductions from schedule")


class TaxDocumentBundle(BaseModel):
    """Complete tax document package."""

    taxpayer_name: str = Field(..., description="Primary taxpayer name")
    taxpayer_ssn: str = Field(..., description="Taxpayer SSN")
    tax_year: int = Field(..., description="Tax year")

    # Forms
    form_1099s: list[Form1099Schema] = Field(default_factory=list, description="All 1099 forms")
    form_w9: FormW9Schema | None = Field(default=None, description="W-9 form if applicable")
    schedules: list[Form1040Schedule] = Field(default_factory=list, description="Tax schedules")

    # Calculated totals
    total_income_reported: float | None = Field(default=None, description="Total income from all forms")
    total_tax_withheld: float | None = Field(default=None, description="Total tax withheld")

    # Processing status
    status: Literal["pending", "validated", "rejected", "review_required"] = Field(
        default="pending", description="Document validation status"
    )
    validation_notes: str | None = Field(default=None, description="Validation notes")
