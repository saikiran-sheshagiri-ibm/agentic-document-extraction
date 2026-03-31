"""Validation rules for extracted data."""

import re
from datetime import date, datetime
from typing import Any, Callable

from pydantic import BaseModel, Field


class ValidationRule(BaseModel):
    """Definition of a validation rule."""

    rule_name: str = Field(..., description="Unique rule name")
    field_name: str = Field(..., description="Field to validate")
    rule_type: str = Field(..., description="Type of validation (regex, range, format, custom)")
    parameters: dict[str, Any] = Field(default_factory=dict, description="Rule parameters")
    error_message: str = Field(..., description="Error message if validation fails")
    severity: str = Field(default="error", description="Severity: error, warning, info")


class ValidationResult(BaseModel):
    """Result of a validation check."""

    rule_name: str
    field_name: str
    passed: bool
    error_message: str | None = None
    severity: str = "error"
    details: dict[str, Any] = Field(default_factory=dict)


class FieldValidator:
    """Validator for extracted fields using configurable rules."""

    def __init__(self) -> None:
        """Initialize field validator with common rules."""
        self.rules: dict[str, list[ValidationRule]] = {}
        self._init_common_rules()

    def _init_common_rules(self) -> None:
        """Initialize common validation rules."""
        # SSN validation
        self.add_rule(
            ValidationRule(
                rule_name="ssn_format",
                field_name="ssn",
                rule_type="regex",
                parameters={"pattern": r"^\d{3}-\d{2}-\d{4}$|^\d{9}$"},
                error_message="SSN must be in format XXX-XX-XXXX or XXXXXXXXX",
            )
        )

        # EIN validation
        self.add_rule(
            ValidationRule(
                rule_name="ein_format",
                field_name="ein",
                rule_type="regex",
                parameters={"pattern": r"^\d{2}-\d{7}$"},
                error_message="EIN must be in format XX-XXXXXXX",
            )
        )

        # Email validation
        self.add_rule(
            ValidationRule(
                rule_name="email_format",
                field_name="email",
                rule_type="regex",
                parameters={"pattern": r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$"},
                error_message="Invalid email format",
            )
        )

        # Phone validation
        self.add_rule(
            ValidationRule(
                rule_name="phone_format",
                field_name="phone",
                rule_type="regex",
                parameters={"pattern": r"^\+?1?\d{10,14}$"},
                error_message="Invalid phone number format",
            )
        )

        # Date range validation (not in future for most documents)
        self.add_rule(
            ValidationRule(
                rule_name="date_not_future",
                field_name="date",
                rule_type="date_range",
                parameters={"max_date": "today"},
                error_message="Date cannot be in the future",
            )
        )

    def add_rule(self, rule: ValidationRule) -> None:
        """Add a validation rule."""
        if rule.field_name not in self.rules:
            self.rules[rule.field_name] = []
        self.rules[rule.field_name].append(rule)

    def validate_field(self, field_name: str, value: Any) -> list[ValidationResult]:
        """
        Validate a field value against all applicable rules.

        Args:
            field_name: Name of the field
            value: Field value to validate

        Returns:
            List of validation results
        """
        results: list[ValidationResult] = []

        if field_name not in self.rules:
            return results

        for rule in self.rules[field_name]:
            result = self._apply_rule(rule, value)
            results.append(result)

        return results

    def _apply_rule(self, rule: ValidationRule, value: Any) -> ValidationResult:
        """Apply a single validation rule."""
        if rule.rule_type == "regex":
            return self._validate_regex(rule, value)
        elif rule.rule_type == "range":
            return self._validate_range(rule, value)
        elif rule.rule_type == "date_range":
            return self._validate_date_range(rule, value)
        elif rule.rule_type == "format":
            return self._validate_format(rule, value)
        else:
            return ValidationResult(
                rule_name=rule.rule_name,
                field_name=rule.field_name,
                passed=True,
                severity=rule.severity,
            )

    def _validate_regex(self, rule: ValidationRule, value: Any) -> ValidationResult:
        """Validate using regex pattern."""
        pattern = rule.parameters.get("pattern", "")
        value_str = str(value) if value is not None else ""

        passed = bool(re.match(pattern, value_str))

        return ValidationResult(
            rule_name=rule.rule_name,
            field_name=rule.field_name,
            passed=passed,
            error_message=None if passed else rule.error_message,
            severity=rule.severity,
            details={"value": value_str, "pattern": pattern},
        )

    def _validate_range(self, rule: ValidationRule, value: Any) -> ValidationResult:
        """Validate numeric range."""
        min_val = rule.parameters.get("min")
        max_val = rule.parameters.get("max")

        try:
            num_value = float(value)
            passed = True

            if min_val is not None and num_value < min_val:
                passed = False
            if max_val is not None and num_value > max_val:
                passed = False

            return ValidationResult(
                rule_name=rule.rule_name,
                field_name=rule.field_name,
                passed=passed,
                error_message=None if passed else rule.error_message,
                severity=rule.severity,
                details={"value": num_value, "min": min_val, "max": max_val},
            )
        except (ValueError, TypeError):
            return ValidationResult(
                rule_name=rule.rule_name,
                field_name=rule.field_name,
                passed=False,
                error_message=f"Value '{value}' is not a valid number",
                severity=rule.severity,
            )

    def _validate_date_range(self, rule: ValidationRule, value: Any) -> ValidationResult:
        """Validate date range."""
        min_date_param = rule.parameters.get("min_date")
        max_date_param = rule.parameters.get("max_date")

        if isinstance(value, str):
            try:
                value = datetime.fromisoformat(value).date()
            except ValueError:
                return ValidationResult(
                    rule_name=rule.rule_name,
                    field_name=rule.field_name,
                    passed=False,
                    error_message=f"Invalid date format: {value}",
                    severity=rule.severity,
                )

        if not isinstance(value, date):
            return ValidationResult(
                rule_name=rule.rule_name,
                field_name=rule.field_name,
                passed=False,
                error_message=f"Value is not a date: {value}",
                severity=rule.severity,
            )

        today = date.today()
        min_date = today if min_date_param == "today" else min_date_param
        max_date = today if max_date_param == "today" else max_date_param

        passed = True
        if min_date and value < min_date:
            passed = False
        if max_date and value > max_date:
            passed = False

        return ValidationResult(
            rule_name=rule.rule_name,
            field_name=rule.field_name,
            passed=passed,
            error_message=None if passed else rule.error_message,
            severity=rule.severity,
            details={"value": str(value), "min_date": str(min_date), "max_date": str(max_date)},
        )

    def _validate_format(self, rule: ValidationRule, value: Any) -> ValidationResult:
        """Validate specific format."""
        format_type = rule.parameters.get("format_type")
        passed = True
        error_message = None

        if format_type == "currency":
            # Validate currency format
            try:
                float(value)
            except (ValueError, TypeError):
                passed = False
                error_message = f"Invalid currency value: {value}"

        return ValidationResult(
            rule_name=rule.rule_name,
            field_name=rule.field_name,
            passed=passed,
            error_message=error_message,
            severity=rule.severity,
        )
