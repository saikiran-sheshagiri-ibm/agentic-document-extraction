"""Business rules for document processing and validation."""

from datetime import date, timedelta
from typing import Any

from pydantic import BaseModel, Field


class BusinessRule(BaseModel):
    """Definition of a business rule."""

    rule_id: str = Field(..., description="Unique rule identifier")
    rule_name: str = Field(..., description="Human-readable rule name")
    description: str = Field(..., description="Rule description")
    rule_category: str = Field(..., description="Category: kyc, loan, invoice, tax, etc.")
    enabled: bool = Field(default=True, description="Whether rule is active")
    priority: int = Field(default=5, ge=1, le=10, description="Priority (1=highest)")


class KYCBusinessRules:
    """Business rules specific to KYC processing."""

    @staticmethod
    def validate_id_not_expired(expiry_date: date | None) -> tuple[bool, str | None]:
        """
        Validate that ID document is not expired.

        Args:
            expiry_date: Document expiry date

        Returns:
            Tuple of (is_valid, error_message)
        """
        if expiry_date is None:
            return True, None

        if expiry_date < date.today():
            return False, f"Document expired on {expiry_date}"

        return True, None

    @staticmethod
    def validate_id_expiring_soon(expiry_date: date | None, days_threshold: int = 30) -> tuple[bool, str | None]:
        """
        Check if ID is expiring soon (warning, not error).

        Args:
            expiry_date: Document expiry date
            days_threshold: Days before expiry to warn

        Returns:
            Tuple of (is_valid, warning_message)
        """
        if expiry_date is None:
            return True, None

        threshold_date = date.today() + timedelta(days=days_threshold)
        if expiry_date <= threshold_date:
            return False, f"Document expires soon on {expiry_date}"

        return True, None

    @staticmethod
    def validate_age_requirement(date_of_birth: date, minimum_age: int = 18) -> tuple[bool, str | None]:
        """
        Validate that person meets minimum age requirement.

        Args:
            date_of_birth: Date of birth
            minimum_age: Minimum age required

        Returns:
            Tuple of (is_valid, error_message)
        """
        today = date.today()
        age = today.year - date_of_birth.year - ((today.month, today.day) < (date_of_birth.month, date_of_birth.day))

        if age < minimum_age:
            return False, f"Applicant must be at least {minimum_age} years old (current age: {age})"

        return True, None

    @staticmethod
    def validate_name_match(name1: str, name2: str, threshold: float = 0.8) -> tuple[bool, str | None]:
        """
        Validate that two names match (allowing for minor variations).

        Args:
            name1: First name
            name2: Second name
            threshold: Similarity threshold (0-1)

        Returns:
            Tuple of (is_valid, error_message)
        """
        # Simple implementation - in production, use fuzzy matching
        name1_clean = name1.lower().strip()
        name2_clean = name2.lower().strip()

        if name1_clean == name2_clean:
            return True, None

        # Check if one name contains the other
        if name1_clean in name2_clean or name2_clean in name1_clean:
            return True, None

        return False, f"Names do not match: '{name1}' vs '{name2}'"


class LoanBusinessRules:
    """Business rules specific to loan processing."""

    @staticmethod
    def validate_debt_to_income_ratio(
        monthly_debt: float, monthly_income: float, max_ratio: float = 0.43
    ) -> tuple[bool, str | None]:
        """
        Validate debt-to-income ratio.

        Args:
            monthly_debt: Total monthly debt payments
            monthly_income: Monthly gross income
            max_ratio: Maximum acceptable DTI ratio

        Returns:
            Tuple of (is_valid, error_message)
        """
        if monthly_income <= 0:
            return False, "Monthly income must be greater than zero"

        dti_ratio = monthly_debt / monthly_income

        if dti_ratio > max_ratio:
            return False, f"DTI ratio {dti_ratio:.2%} exceeds maximum {max_ratio:.2%}"

        return True, None

    @staticmethod
    def validate_employment_stability(
        employment_months: int, required_months: int = 24
    ) -> tuple[bool, str | None]:
        """
        Validate employment stability.

        Args:
            employment_months: Months in current employment
            required_months: Required months of employment

        Returns:
            Tuple of (is_valid, error_message)
        """
        if employment_months < required_months:
            return False, f"Employment duration {employment_months} months is less than required {required_months}"

        return True, None

    @staticmethod
    def validate_income_consistency(income_sources: list[float], variance_threshold: float = 0.2) -> tuple[bool, str | None]:
        """
        Validate income consistency across multiple sources/periods.

        Args:
            income_sources: List of income amounts
            variance_threshold: Maximum acceptable variance

        Returns:
            Tuple of (is_valid, error_message)
        """
        if len(income_sources) < 2:
            return True, None

        avg_income = sum(income_sources) / len(income_sources)
        max_variance = max(abs(income - avg_income) / avg_income for income in income_sources)

        if max_variance > variance_threshold:
            return False, f"Income variance {max_variance:.2%} exceeds threshold {variance_threshold:.2%}"

        return True, None


class InvoiceBusinessRules:
    """Business rules specific to invoice processing."""

    @staticmethod
    def validate_line_items_sum(line_items_total: float, stated_subtotal: float, tolerance: float = 0.01) -> tuple[bool, str | None]:
        """
        Validate that line items sum matches stated subtotal.

        Args:
            line_items_total: Sum of line items
            stated_subtotal: Stated subtotal on invoice
            tolerance: Acceptable difference

        Returns:
            Tuple of (is_valid, error_message)
        """
        difference = abs(line_items_total - stated_subtotal)

        if difference > tolerance:
            return False, f"Line items total ${line_items_total:.2f} does not match subtotal ${stated_subtotal:.2f}"

        return True, None

    @staticmethod
    def validate_tax_calculation(subtotal: float, tax_amount: float, tax_rate: float = 0.0) -> tuple[bool, str | None]:
        """
        Validate tax calculation.

        Args:
            subtotal: Invoice subtotal
            tax_amount: Stated tax amount
            tax_rate: Expected tax rate (if known)

        Returns:
            Tuple of (is_valid, error_message)
        """
        if tax_rate > 0:
            expected_tax = subtotal * tax_rate
            difference = abs(expected_tax - tax_amount)

            if difference > 0.01:
                return False, f"Tax amount ${tax_amount:.2f} does not match expected ${expected_tax:.2f}"

        return True, None

    @staticmethod
    def validate_duplicate_invoice(
        invoice_number: str, vendor_id: str, existing_invoices: list[dict[str, Any]]
    ) -> tuple[bool, str | None]:
        """
        Check for duplicate invoice.

        Args:
            invoice_number: Invoice number
            vendor_id: Vendor identifier
            existing_invoices: List of existing invoices

        Returns:
            Tuple of (is_valid, error_message)
        """
        for existing in existing_invoices:
            if existing.get("invoice_number") == invoice_number and existing.get("vendor_id") == vendor_id:
                return False, f"Duplicate invoice: {invoice_number} from vendor {vendor_id}"

        return True, None


class TaxBusinessRules:
    """Business rules specific to tax document processing."""

    @staticmethod
    def validate_w2_calculations(
        wages: float, social_security_wages: float, medicare_wages: float
    ) -> tuple[bool, str | None]:
        """
        Validate W-2 wage calculations.

        Args:
            wages: Box 1 wages
            social_security_wages: Box 3 wages
            medicare_wages: Box 5 wages

        Returns:
            Tuple of (is_valid, error_message)
        """
        # Medicare wages should generally equal or exceed wages
        if medicare_wages < wages - 0.01:
            return False, f"Medicare wages ${medicare_wages:.2f} less than wages ${wages:.2f}"

        return True, None

    @staticmethod
    def validate_tax_year_current(tax_year: int, allow_future: bool = False) -> tuple[bool, str | None]:
        """
        Validate tax year is reasonable.

        Args:
            tax_year: Tax year from document
            allow_future: Whether to allow future years

        Returns:
            Tuple of (is_valid, error_message)
        """
        current_year = date.today().year
        max_year = current_year + 1 if allow_future else current_year

        if tax_year > max_year:
            return False, f"Tax year {tax_year} is in the future"

        if tax_year < current_year - 7:
            return False, f"Tax year {tax_year} is too old (more than 7 years)"

        return True, None
