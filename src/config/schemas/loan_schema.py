"""Loan document schema definitions."""

from datetime import date
from typing import Literal

from pydantic import BaseModel, Field


class PayStubSchema(BaseModel):
    """Schema for pay stub/payslip documents."""

    employee_name: str = Field(..., description="Employee name")
    employer_name: str = Field(..., description="Employer/company name")
    pay_period_start: date = Field(..., description="Pay period start date")
    pay_period_end: date = Field(..., description="Pay period end date")
    pay_date: date = Field(..., description="Payment date")
    gross_pay: float = Field(..., description="Gross pay amount")
    net_pay: float = Field(..., description="Net pay after deductions")
    year_to_date_gross: float | None = Field(default=None, description="Year-to-date gross income")
    year_to_date_net: float | None = Field(default=None, description="Year-to-date net income")
    deductions: dict[str, float] = Field(default_factory=dict, description="Deductions breakdown")
    currency: str = Field(default="USD", description="Currency code")


class W2Schema(BaseModel):
    """Schema for W-2 tax form."""

    tax_year: int = Field(..., description="Tax year")
    employee_name: str = Field(..., description="Employee name")
    employee_ssn: str = Field(..., description="Employee SSN (masked)")
    employer_name: str = Field(..., description="Employer name")
    employer_ein: str = Field(..., description="Employer EIN")
    wages_tips_compensation: float = Field(..., description="Box 1: Wages, tips, other compensation")
    federal_income_tax_withheld: float = Field(..., description="Box 2: Federal income tax withheld")
    social_security_wages: float | None = Field(default=None, description="Box 3: Social security wages")
    social_security_tax_withheld: float | None = Field(default=None, description="Box 4: Social security tax withheld")
    medicare_wages: float | None = Field(default=None, description="Box 5: Medicare wages and tips")
    medicare_tax_withheld: float | None = Field(default=None, description="Box 6: Medicare tax withheld")


class TaxReturnSchema(BaseModel):
    """Schema for tax return (1040) documents."""

    tax_year: int = Field(..., description="Tax year")
    taxpayer_name: str = Field(..., description="Primary taxpayer name")
    spouse_name: str | None = Field(default=None, description="Spouse name if filing jointly")
    filing_status: Literal["single", "married_joint", "married_separate", "head_of_household", "widow"] = Field(
        ..., description="Filing status"
    )
    total_income: float = Field(..., description="Total income")
    adjusted_gross_income: float = Field(..., description="Adjusted gross income (AGI)")
    taxable_income: float = Field(..., description="Taxable income")
    total_tax: float = Field(..., description="Total tax")
    federal_tax_withheld: float | None = Field(default=None, description="Federal income tax withheld")
    refund_amount: float | None = Field(default=None, description="Refund amount")
    amount_owed: float | None = Field(default=None, description="Amount owed")


class LoanApplicationSchema(BaseModel):
    """Schema for complete loan application package."""

    application_id: str = Field(..., description="Loan application ID")
    applicant_name: str = Field(..., description="Primary applicant name")
    co_applicant_name: str | None = Field(default=None, description="Co-applicant name")
    loan_type: Literal["personal", "mortgage", "auto", "business", "student"] = Field(..., description="Type of loan")
    loan_amount: float = Field(..., description="Requested loan amount")
    loan_purpose: str | None = Field(default=None, description="Purpose of loan")

    # Income verification
    pay_stubs: list[PayStubSchema] = Field(default_factory=list, description="Recent pay stubs")
    w2_forms: list[W2Schema] = Field(default_factory=list, description="W-2 forms")
    tax_returns: list[TaxReturnSchema] = Field(default_factory=list, description="Tax returns")

    # Calculated fields
    total_annual_income: float | None = Field(default=None, description="Calculated total annual income")
    debt_to_income_ratio: float | None = Field(default=None, description="Debt-to-income ratio")
    credit_score: int | None = Field(default=None, description="Credit score")

    # Application status
    status: Literal["pending", "approved", "rejected", "review_required"] = Field(
        default="pending", description="Application status"
    )
    underwriting_notes: str | None = Field(default=None, description="Underwriting notes")
