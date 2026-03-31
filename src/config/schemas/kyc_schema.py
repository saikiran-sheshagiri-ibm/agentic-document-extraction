"""KYC document schema definitions."""

from datetime import date
from typing import Literal

from pydantic import BaseModel, Field


class IDDocumentSchema(BaseModel):
    """Schema for government-issued ID documents."""

    document_type: Literal["passport", "drivers_license", "national_id", "voter_id"] = Field(
        ..., description="Type of ID document"
    )
    document_number: str = Field(..., description="Unique document number")
    full_name: str = Field(..., description="Full legal name")
    first_name: str | None = Field(default=None, description="First name")
    middle_name: str | None = Field(default=None, description="Middle name")
    last_name: str | None = Field(default=None, description="Last name")
    date_of_birth: date = Field(..., description="Date of birth")
    gender: Literal["M", "F", "X", "other"] | None = Field(default=None, description="Gender")
    nationality: str | None = Field(default=None, description="Nationality")
    issue_date: date | None = Field(default=None, description="Document issue date")
    expiry_date: date | None = Field(default=None, description="Document expiry date")
    issuing_authority: str | None = Field(default=None, description="Issuing authority")
    address: str | None = Field(default=None, description="Address on document")
    photo_available: bool = Field(default=False, description="Whether photo is present")


class BankStatementSchema(BaseModel):
    """Schema for bank statement documents."""

    account_holder_name: str = Field(..., description="Account holder name")
    account_number: str = Field(..., description="Bank account number (masked if needed)")
    bank_name: str = Field(..., description="Name of the bank")
    statement_period_start: date = Field(..., description="Statement period start date")
    statement_period_end: date = Field(..., description="Statement period end date")
    opening_balance: float = Field(..., description="Opening balance")
    closing_balance: float = Field(..., description="Closing balance")
    currency: str = Field(default="USD", description="Currency code")
    address: str | None = Field(default=None, description="Account holder address")
    total_deposits: float | None = Field(default=None, description="Total deposits in period")
    total_withdrawals: float | None = Field(default=None, description="Total withdrawals in period")
    average_balance: float | None = Field(default=None, description="Average balance")


class UtilityBillSchema(BaseModel):
    """Schema for utility bill documents."""

    bill_type: Literal["electricity", "gas", "water", "internet", "phone"] = Field(..., description="Type of utility")
    account_holder_name: str = Field(..., description="Account holder name")
    service_address: str = Field(..., description="Service address")
    billing_address: str | None = Field(default=None, description="Billing address if different")
    account_number: str = Field(..., description="Utility account number")
    bill_date: date = Field(..., description="Bill date")
    due_date: date | None = Field(default=None, description="Payment due date")
    total_amount: float = Field(..., description="Total bill amount")
    currency: str = Field(default="USD", description="Currency code")
    service_provider: str | None = Field(default=None, description="Utility service provider")


class KYCDocumentBundle(BaseModel):
    """Complete KYC document bundle for a customer."""

    customer_id: str = Field(..., description="Unique customer identifier")
    primary_id: IDDocumentSchema = Field(..., description="Primary identification document")
    secondary_id: IDDocumentSchema | None = Field(default=None, description="Secondary identification (if required)")
    proof_of_address: UtilityBillSchema | BankStatementSchema | None = Field(
        default=None, description="Proof of address document"
    )
    bank_statement: BankStatementSchema | None = Field(default=None, description="Bank statement for verification")
    status: Literal["pending", "verified", "rejected", "review_required"] = Field(
        default="pending", description="KYC verification status"
    )
    verification_notes: str | None = Field(default=None, description="Notes from verification process")
